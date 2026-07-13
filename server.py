"""
Symbolic Fast — local web server.
Generative Heuristic Engine: flash an equation, write your own read of it —
not solving it, just generating a fast take — then optionally show its
origin/context. Not a quiz, not correctness-checked; the mechanism is volume
and repetition of the generative act itself, building a map of what's out
there so equations carry less cognitive load when they show up in real papers.

Usage:
    python server.py          # port 5000
    python server.py 8080     # custom port

Access locally : http://localhost:5000
"""
import os, json, sys, socket, glob, tempfile, hashlib
from flask import Flask, jsonify, request, send_from_directory

BASE          = os.path.dirname(os.path.abspath(__file__))
TAXONOMY_DIR  = os.path.join(BASE, 'taxonomy')
STATE_DIR     = os.path.join(BASE, 'state_vectors')
QUEUE_PATH    = os.path.join(BASE, 'ai_queue.json')
ENRICH_QUEUE_PATH = os.path.join(BASE, 'enrichment_queue.json')
SESSION_PATH  = os.path.join(BASE, 'session.json')
PROMPTS_PATH  = os.path.join(BASE, 'prompts.json')
INDEX_HTML_PATH = os.path.join(BASE, 'index.html')

app = Flask(__name__)


@app.after_request
def no_cache_by_default(response):
    """Every response except vendored static assets must never be cached --
    the frontend-version gate (426 on stale saves) and every read route are
    only correct if a refresh actually reaches the server. Without this,
    browser caching behavior for '/' and '/api/*' was entirely unspecified
    (verified: zero Cache-Control/ETag/Expires headers were being sent at
    all), meaning "just refresh" was not actually a guaranteed fix -- a
    heuristically-cached copy could satisfy the reload and the page would
    still be running the exact stale code the reload was meant to replace.
    Vendored KaTeX assets are the deliberate exception: they never change,
    so Flask's own default conditional-GET caching for them is correct."""
    if not request.path.startswith('/vendor/'):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response


def frontend_version():
    """Hash of index.html's current bytes on disk. Recomputed fresh every
    call (the file is tens of KB, hashing it is sub-millisecond -- not worth
    caching and risking a stale cache being the thing that defeats the
    freshness check it exists to provide)."""
    with open(INDEX_HTML_PATH, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def require_current_frontend(data):
    """Gate for every mutating endpoint: reject outright if the request
    didn't come from the frontend currently on disk. A tab open since before
    some fix landed silently reintroduces whatever that fix was supposed to
    prevent -- this is what actually caused real data corruption on
    2026-07-10 (see PROJECT_NOTES.md). Client-side polling/warning is a
    courtesy; this is the actual enforcement, since a stale page can't be
    trusted to police itself. 426 Upgrade Required is the exact HTTP status
    for 'the client must upgrade before this request can be fulfilled.'"""
    client_version = (data or {}).get('frontend_version')
    current = frontend_version()
    if client_version != current:
        return jsonify({
            'error': 'This page is running an outdated version -- reload (Ctrl+Shift+R) before this can be saved.',
            'current_version': current,
        }), 426
    return None

# ---------------------------------------------------------------------------
# JSON / file helpers
# ---------------------------------------------------------------------------

def load_json(path, default):
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    return default


def atomic_write_text(path, content):
    """open(path, 'w') truncates the file to zero bytes immediately, before
    any content is written -- if the process is killed (e.g. a forceful
    server restart) between that truncation and the write completing, the
    file is left empty, not reverted. Write to a temp file in the same
    directory first, then atomically replace the target -- the file is
    always either fully the old content or fully the new content, never a
    truncated in-between state."""
    d = os.path.dirname(path) or '.'
    fd, tmp_path = tempfile.mkstemp(dir=d, prefix='.tmp_')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)  # atomic on both POSIX and Windows
    except BaseException:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


def save_json(path, data):
    atomic_write_text(path, json.dumps(data, indent=2, ensure_ascii=False))


def content_hash(text):
    """Optimistic-concurrency guard: if two browser tabs/windows are open on
    the same equation (one forgotten, one actively used), the stale one's
    in-memory copy is from whenever IT loaded, not now. Every GET returns a
    hash of what's actually on disk; every save must send back the hash it
    last loaded. If the current on-disk hash doesn't match, something else
    changed this file since the tab that's saving last looked at it -- refuse
    the write instead of silently clobbering newer content with older."""
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


# ---------------------------------------------------------------------------
# Taxonomy — read straight off disk every call (small corpus, always fresh,
# no cache-invalidation to get wrong while the CLI tool is writing files
# alongside a running server). Domain folders can nest arbitrarily deep
# (e.g. taxonomy/quantum_mechanics/fermi_equations/) to let a domain grow
# its own resolution later without restructuring anything.
# ---------------------------------------------------------------------------

def load_all_equations():
    out = []
    for path in sorted(glob.glob(os.path.join(TAXONOMY_DIR, '**', '*.json'), recursive=True)):
        with open(path, encoding='utf-8') as f:
            eq = json.load(f)
        rel_dir = os.path.relpath(os.path.dirname(path), TAXONOMY_DIR)
        eq['_domain_slug'] = rel_dir.replace(os.sep, '/')
        out.append(eq)
    return out


def taxonomy_path(domain_slug, eq_id):
    return os.path.join(TAXONOMY_DIR, *domain_slug.split('/'), f'{eq_id}.json')


def state_paths(domain_slug, eq_id):
    d = os.path.join(STATE_DIR, *domain_slug.split('/'))
    os.makedirs(d, exist_ok=True)
    return (os.path.join(d, f'{eq_id}.txt'), os.path.join(d, f'{eq_id}_insights.txt'))


def enrichment_path(domain_slug, eq_id):
    d = os.path.join(STATE_DIR, *domain_slug.split('/'))
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f'{eq_id}_enrichment.txt')

# ---------------------------------------------------------------------------
# Routes — static
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    """Inject this exact file's own hash into the page it's serving, so the
    client always knows precisely which version it was actually given --
    zero race window, unlike fetching the version separately after load."""
    with open(INDEX_HTML_PATH, encoding='utf-8') as f:
        html = f.read()
    html = html.replace('__FRONTEND_VERSION__', frontend_version())
    return html, 200, {'Content-Type': 'text/html; charset=utf-8'}


@app.route('/vendor/<path:filename>')
def vendor(filename):
    return send_from_directory(os.path.join(BASE, 'vendor'), filename)

# ---------------------------------------------------------------------------
# Routes — API
# ---------------------------------------------------------------------------

@app.route('/api/domains')
def api_domains():
    """Tree of domain nodes with rolled-up counts, so picking an ancestor
    (e.g. 'quantum_mechanics') includes equations nested under it (e.g.
    'quantum_mechanics/fermi_equations') without having to enumerate leaves."""
    nodes = {}
    for eq in load_all_equations():
        slug_parts = eq['_domain_slug'].split('/')
        disp_parts = [d.strip() for d in eq['domain'].split('>')]
        if len(disp_parts) != len(slug_parts):
            disp_parts = slug_parts  # malformed breadcrumb -- fall back to slugs, don't crash
        for depth in range(len(slug_parts)):
            prefix = '/'.join(slug_parts[:depth + 1])
            node = nodes.setdefault(prefix, {'slug': prefix, 'display': disp_parts[depth], 'depth': depth, 'count': 0})
            node['count'] += 1
    return jsonify(sorted(nodes.values(), key=lambda n: n['slug']))


@app.route('/api/deck')
def api_deck():
    """Ordered list of equation summaries for the fast-pass loop.
    Full field content included -- the corpus is tiny, no reason to round-trip."""
    domain = request.args.get('domain')  # slug, or omitted for all; matches this node AND everything nested under it
    eqs = load_all_equations()
    if domain:
        eqs = [e for e in eqs if e['_domain_slug'] == domain or e['_domain_slug'].startswith(domain + '/')]
    return jsonify(eqs)


def conflict_check(current_text, expected_hash):
    """None if the save may proceed. Otherwise a (body, status) pair to
    return immediately -- expected_hash missing/wrong means either an old
    frontend (pre-dates this check) or, the real target, a stale tab that
    loaded this content before some other tab (or the CLI) changed it."""
    if expected_hash is None:
        return jsonify({'error': 'expected_hash is required'}), 400
    actual_hash = content_hash(current_text)
    if expected_hash != actual_hash:
        return jsonify({
            'error': 'conflict: this content changed elsewhere since you loaded it -- refusing to overwrite',
            'current_text': current_text, 'current_hash': actual_hash,
        }), 409
    return None


@app.route('/api/equation/<path:domain>/<eq_id>')
def api_get_equation(domain, eq_id):
    """Single equation, read fresh off disk. `/api/deck` is loaded once per
    domain-filter change and held in the browser's memory -- if a description
    gets edited (via this server's own /api/description route, or by the CLI,
    or by hand) while that deck is still loaded, the in-memory copy goes
    stale. This route lets the frontend re-confirm truth on every single
    equation view, the same way state/insight/marks/enrichment already do,
    instead of trusting a bulk-loaded snapshot that could be minutes old."""
    path = taxonomy_path(domain, eq_id)
    if not os.path.exists(path):
        return jsonify({'error': 'no such equation'}), 404
    with open(path, encoding='utf-8') as f:
        eq = json.load(f)
    eq['_domain_slug'] = domain
    eq['_description_hash'] = content_hash(eq.get('description', ''))
    return jsonify(eq)


@app.route('/api/description/<path:domain>/<eq_id>', methods=['POST'])
def api_save_description(domain, eq_id):
    """Nathan overwriting the description himself -- e.g. pasting in a richer
    Wikipedia definition. Rewrites only the `description` field, preserves
    everything else (id, name, latex, domain, difficulty, source, added) and
    their order."""
    path = taxonomy_path(domain, eq_id)
    if not os.path.exists(path):
        return jsonify({'error': 'no such equation'}), 404
    data = request.get_json(silent=True)  # silent=True so a malformed sendBeacon payload 400s instead of 500ing
    if data is None:
        return jsonify({'error': 'invalid or missing JSON body'}), 400
    stale = require_current_frontend(data)
    if stale:
        return stale
    text = data.get('text', '')
    with open(path, encoding='utf-8') as f:
        eq = json.load(f)
    conflict = conflict_check(eq.get('description', ''), data.get('expected_hash'))
    if conflict:
        return conflict
    eq['description'] = text
    atomic_write_text(path, json.dumps(eq, indent=2, ensure_ascii=False))
    return jsonify({'ok': True, 'new_hash': content_hash(text)})


@app.route('/api/state/<path:domain>/<eq_id>')
def api_get_state(domain, eq_id):
    txt_path, _ = state_paths(domain, eq_id)
    text = open(txt_path, encoding='utf-8').read() if os.path.exists(txt_path) else ''
    return jsonify({'text': text, 'hash': content_hash(text)})


@app.route('/api/state/<path:domain>/<eq_id>', methods=['POST'])
def api_save_state(domain, eq_id):
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({'error': 'invalid or missing JSON body'}), 400
    stale = require_current_frontend(data)
    if stale:
        return stale
    text = data.get('text', '')
    txt_path, _ = state_paths(domain, eq_id)
    current = open(txt_path, encoding='utf-8').read() if os.path.exists(txt_path) else ''
    conflict = conflict_check(current, data.get('expected_hash'))
    if conflict:
        return conflict
    atomic_write_text(txt_path, text)
    return jsonify({'ok': True, 'new_hash': content_hash(text)})


@app.route('/api/insight/<path:domain>/<eq_id>')
def api_get_insight(domain, eq_id):
    _, insight_path = state_paths(domain, eq_id)
    text = open(insight_path, encoding='utf-8').read() if os.path.exists(insight_path) else ''
    return jsonify({'text': text, 'hash': content_hash(text)})


@app.route('/api/insight/<path:domain>/<eq_id>', methods=['POST'])
def api_save_insight(domain, eq_id):
    """Nathan can write here directly from the browser (papers, further
    reading, his own notes) -- same file the `insight` CLI command writes,
    same overwrite semantics. No --sources requirement here: that guardrail
    is CLI-only discipline against AI hallucination, not a rule for Nathan's
    own writing."""
    data = request.get_json(silent=True)  # silent=True so a malformed sendBeacon payload 400s instead of 500ing
    if data is None:
        return jsonify({'error': 'invalid or missing JSON body'}), 400
    stale = require_current_frontend(data)
    if stale:
        return stale
    text = data.get('text', '')
    _, insight_path = state_paths(domain, eq_id)
    current = open(insight_path, encoding='utf-8').read() if os.path.exists(insight_path) else ''
    conflict = conflict_check(current, data.get('expected_hash'))
    if conflict:
        return conflict
    atomic_write_text(insight_path, text)
    return jsonify({'ok': True, 'new_hash': content_hash(text)})


@app.route('/api/queue/<path:domain>/<eq_id>', methods=['POST'])
def api_queue(domain, eq_id):
    data = request.get_json(silent=True) or {}
    stale = require_current_frontend(data)
    if stale:
        return stale
    ref = f'{domain}/{eq_id}'
    q = load_json(QUEUE_PATH, {'pending': [], 'processed': []})
    if ref not in q['pending']:
        q['pending'].append(ref)
    save_json(QUEUE_PATH, q)
    return jsonify({'ok': True})


@app.route('/api/marks/<path:domain>/<eq_id>')
def api_get_marks(domain, eq_id):
    """Which zones (thought / description) are currently marked for enrichment.
    Same philosophy as ai_queue.json's deep-insight queue (additive, never a
    correctness check), just lighter and targeted at one specific zone."""
    ref = f'{domain}/{eq_id}'
    q = load_json(ENRICH_QUEUE_PATH, {'pending': [], 'processed': []})
    marked = {item['target'] for item in q['pending'] if item['ref'] == ref}
    return jsonify({'thought': 'thought' in marked, 'description': 'description' in marked})


@app.route('/api/marks/<path:domain>/<eq_id>', methods=['POST'])
def api_set_marks(domain, eq_id):
    data = request.json or {}
    stale = require_current_frontend(data)
    if stale:
        return stale
    target = data.get('target')
    marked = bool(data.get('marked'))
    if target not in ('thought', 'description'):
        return jsonify({'error': "target must be 'thought' or 'description'"}), 400
    ref = f'{domain}/{eq_id}'
    q = load_json(ENRICH_QUEUE_PATH, {'pending': [], 'processed': []})
    exists = any(item['ref'] == ref and item['target'] == target for item in q['pending'])
    if marked and not exists:
        q['pending'].append({'ref': ref, 'target': target})
    elif not marked and exists:
        q['pending'] = [item for item in q['pending'] if not (item['ref'] == ref and item['target'] == target)]
    save_json(ENRICH_QUEUE_PATH, q)
    return jsonify({'ok': True})


@app.route('/api/enrichment/<path:domain>/<eq_id>')
def api_get_enrichment(domain, eq_id):
    path = enrichment_path(domain, eq_id)
    text = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    return jsonify({'text': text})


@app.route('/api/session')
def api_get_session():
    return jsonify(load_json(SESSION_PATH, {'domain_filter': None, 'index': 0, 'shuffle': False}))


@app.route('/api/session', methods=['POST'])
def api_save_session():
    data = request.json or {}
    stale = require_current_frontend(data)
    if stale:
        return stale
    save_json(SESSION_PATH, {
        'domain_filter': data.get('domain_filter'),
        'index':         data.get('index', 0),
        'shuffle':       bool(data.get('shuffle', False)),
    })
    return jsonify({'ok': True})


@app.route('/api/prompts')
def api_prompts():
    return jsonify(load_json(PROMPTS_PATH, []))

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000

    try:
        local_ip = socket.gethostbyname(socket.gethostname())
    except Exception:
        local_ip = '127.0.0.1'

    print("=" * 60)
    print("  Symbolic Fast — Generative Heuristic Engine")
    print("=" * 60)
    print(f"  Local   : http://localhost:{port}")
    print(f"  Network : http://{local_ip}:{port}")
    print("=" * 60)
    print("  Stop with Ctrl+C")
    print()
    app.run(host='0.0.0.0', port=port, debug=False)
