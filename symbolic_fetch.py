"""
Symbolic Fast — CLI tool for the AI slow-pass.
Used by Claude to read what Nathan generated and write ENRICHMENT back to
disk -- additive, redirecting, connective (papers, history, motivating
problems, what his framing points at). Never a correctness check, never a
grade. See prompts.json's "enrichment-philosophy" entry before writing
anything back. Two depths: `insight` (deep, no length ceiling, whole-equation)
and `enrich` (lighter, targeted at either his thought or the description).

Commands:
  domains                      -- list domains with equation counts
  list [--domain SLUG]         -- list equation ids in a domain (or all)
  show <domain/id>              -- print full equation + state vector + insight text
  queue <domain/id>              -- mark an equation for a deep insight pass
  pending                        -- list queued equations with their state vector text
  insight <domain/id> --text T --sources URL[,URL...]  -- write a deep, grounded insight (sources required)
  enrich-pending                  -- list equations marked for lighter, targeted enrichment
  enrich <domain/id> --target thought|description --text T --sources URLS  -- append a grounded enrichment
  add-equation <domain> --json PATH   -- add a new equation (reads a JSON object from PATH, or '-' for stdin)
  stats                           -- corpus-wide counts
"""
import sys, io, os, json, argparse, tempfile
from datetime import date

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE          = os.path.dirname(os.path.abspath(__file__))
TAXONOMY_DIR  = os.path.join(BASE, 'taxonomy')
STATE_DIR     = os.path.join(BASE, 'state_vectors')
QUEUE_PATH    = os.path.join(BASE, 'ai_queue.json')
ENRICH_QUEUE_PATH = os.path.join(BASE, 'enrichment_queue.json')

REQUIRED_FIELDS = ['id', 'latex', 'domain', 'difficulty', 'description']


def load_json(path, default):
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    return default


def atomic_write_text(path, content):
    """open(path, 'w') truncates immediately, before any content is written --
    an interrupted process (killed mid-write) leaves the file empty, not
    reverted. Write to a temp file in the same directory, then atomically
    replace the target -- always fully-old or fully-new, never truncated."""
    d = os.path.dirname(path) or '.'
    fd, tmp_path = tempfile.mkstemp(dir=d, prefix='.tmp_')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


def save_json(path, data):
    atomic_write_text(path, json.dumps(data, indent=2, ensure_ascii=False))


def slugify(name):
    return name.strip().lower().replace(' ', '_').replace('&', 'and').replace('/', '_')


def parse_ref(ref):
    """'<domain_slug>/<id>' -> (domain_slug, id). domain_slug may itself contain
    '/' for nested domains (e.g. 'quantum_mechanics/fermi_equations/fermi_golden_rule'),
    so split on the LAST slash, not the first."""
    if '/' not in ref:
        print(f"ERROR: ref must be '<domain_slug>/<id>', got: {ref}")
        sys.exit(1)
    domain, eq_id = ref.rsplit('/', 1)
    return domain, eq_id


def eq_path(domain, eq_id):
    return os.path.join(TAXONOMY_DIR, *domain.split('/'), f'{eq_id}.json')


def state_paths(domain, eq_id):
    d = os.path.join(STATE_DIR, *domain.split('/'))
    os.makedirs(d, exist_ok=True)
    return (os.path.join(d, f'{eq_id}.txt'), os.path.join(d, f'{eq_id}_insights.txt'))


def enrichment_path(domain, eq_id):
    d = os.path.join(STATE_DIR, *domain.split('/'))
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f'{eq_id}_enrichment.txt')


def all_equations():
    """Domain folders can nest arbitrarily deep -- walk the whole tree, not just one level."""
    out = []
    if not os.path.isdir(TAXONOMY_DIR):
        return out
    for root, _dirs, files in os.walk(TAXONOMY_DIR):
        for fname in sorted(files):
            if not fname.endswith('.json'):
                continue
            with open(os.path.join(root, fname), encoding='utf-8') as f:
                eq = json.load(f)
            eq['_domain_slug'] = os.path.relpath(root, TAXONOMY_DIR).replace(os.sep, '/')
            out.append(eq)
    out.sort(key=lambda e: (e['_domain_slug'], e['id']))
    return out

# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_domains(args):
    """Tree of domain nodes with rolled-up counts (a domain's count includes
    everything nested under it), indented by depth."""
    nodes = {}
    for eq in all_equations():
        slug_parts = eq['_domain_slug'].split('/')
        disp_parts = [d.strip() for d in eq['domain'].split('>')]
        if len(disp_parts) != len(slug_parts):
            disp_parts = slug_parts
        for depth in range(len(slug_parts)):
            prefix = '/'.join(slug_parts[:depth + 1])
            node = nodes.setdefault(prefix, {'slug': prefix, 'display': disp_parts[depth], 'depth': depth, 'count': 0})
            node['count'] += 1
    for n in sorted(nodes.values(), key=lambda n: n['slug']):
        indent = '  ' * n['depth']
        print(f"{n['slug']:38} {indent}{n['display']:32} {n['count']:3} equations")


def cmd_list(args):
    for eq in all_equations():
        if args.domain and eq['_domain_slug'] != args.domain:
            continue
        label = eq.get('name') or eq['description'][:60]
        print(f"{eq['_domain_slug']}/{eq['id']:32} {label}")


def cmd_show(args):
    domain, eq_id = parse_ref(args.ref)
    path = eq_path(domain, eq_id)
    if not os.path.exists(path):
        print(f"ERROR: no such equation: {args.ref}")
        sys.exit(1)
    eq = load_json(path, {})
    print(json.dumps(eq, indent=2, ensure_ascii=False))
    txt_path, insight_path = state_paths(domain, eq_id)
    print("\n--- state vector (" + txt_path + ") ---")
    print(open(txt_path, encoding='utf-8').read() if os.path.exists(txt_path) else '(empty)')
    print("\n--- insight (" + insight_path + ") ---")
    print(open(insight_path, encoding='utf-8').read() if os.path.exists(insight_path) else '(none yet)')


def cmd_queue(args):
    domain, eq_id = parse_ref(args.ref)
    if not os.path.exists(eq_path(domain, eq_id)):
        print(f"ERROR: no such equation: {args.ref}")
        sys.exit(1)
    q = load_json(QUEUE_PATH, {'pending': [], 'processed': []})
    if args.ref not in q['pending']:
        q['pending'].append(args.ref)
        save_json(QUEUE_PATH, q)
    print(f"Queued {args.ref} for a deep insight pass.")


def cmd_pending(args):
    q = load_json(QUEUE_PATH, {'pending': [], 'processed': []})
    if not q['pending']:
        print("Nothing pending.")
        return
    print("Enrichment, not review -- ground every one of these against real sources")
    print("(arXiv / Math StackExchange / textbooks / history of science) and write something")
    print("additive: motivating problem, papers worth reading, real connections. Don't write")
    print("from memory -- search first. See prompts.json's 'enrichment-philosophy' entry.\n")
    for ref in q['pending']:
        domain, eq_id = parse_ref(ref)
        eq = load_json(eq_path(domain, eq_id), {})
        txt_path, _ = state_paths(domain, eq_id)
        text = open(txt_path, encoding='utf-8').read() if os.path.exists(txt_path) else ''
        print(f"=== {ref} — {eq.get('name') or eq.get('description', '?')[:70]} ===")
        print(f"latex: {eq.get('latex', '')}")
        print("state vector:")
        print(text if text.strip() else '(empty -- nothing generated yet)')
        print()


def cmd_insight(args):
    domain, eq_id = parse_ref(args.ref)
    if not os.path.exists(eq_path(domain, eq_id)):
        print(f"ERROR: no such equation: {args.ref}")
        sys.exit(1)
    if not args.text.strip():
        print("ERROR: --text must not be empty -- this overwrites the existing insight file; an empty write would erase it.")
        sys.exit(1)
    sources = [s.strip() for s in (args.sources or '').split(',') if s.strip()]
    if not sources:
        print("ERROR: --sources is required (at least one URL) -- ground it before writing it.")
        sys.exit(1)
    _, insight_path = state_paths(domain, eq_id)
    body = args.text.strip() + "\n\nSources:\n" + "\n".join(f"- {s}" for s in sources) + "\n"
    atomic_write_text(insight_path, body)

    q = load_json(QUEUE_PATH, {'pending': [], 'processed': []})
    if args.ref in q['pending']:
        q['pending'].remove(args.ref)
    if args.ref not in q['processed']:
        q['processed'].append(args.ref)
    save_json(QUEUE_PATH, q)
    print(f"Wrote insight for {args.ref} ({len(sources)} source(s)).")


def cmd_enrich_pending(args):
    """Same philosophy as `pending`/`insight` -- additive, never a
    correctness check -- but lighter and targeted at one specific zone:
    either what Nathan wrote in the canvas, or the equation's description."""
    q = load_json(ENRICH_QUEUE_PATH, {'pending': [], 'processed': []})
    if not q['pending']:
        print("Nothing marked for enrichment.")
        return
    for item in q['pending']:
        ref, target = item['ref'], item['target']
        domain, eq_id = parse_ref(ref)
        eq = load_json(eq_path(domain, eq_id), {})
        print(f"=== {ref} [{target}] — {eq.get('name') or eq.get('description', '')[:60]} ===")
        if target == 'description':
            print("description:")
            print(eq.get('description', ''))
        else:
            txt_path, _ = state_paths(domain, eq_id)
            text = open(txt_path, encoding='utf-8').read() if os.path.exists(txt_path) else ''
            print("thought (state vector):")
            print(text if text.strip() else '(empty)')
        print()


def cmd_enrich(args):
    domain, eq_id = parse_ref(args.ref)
    if not os.path.exists(eq_path(domain, eq_id)):
        print(f"ERROR: no such equation: {args.ref}")
        sys.exit(1)
    if args.target not in ('thought', 'description'):
        print("ERROR: --target must be 'thought' or 'description'")
        sys.exit(1)
    if not args.text.strip():
        print("ERROR: --text must not be empty.")
        sys.exit(1)
    sources = [s.strip() for s in (args.sources or '').split(',') if s.strip()]
    if not sources:
        print("ERROR: --sources is required (at least one URL) -- ground it before writing it.")
        sys.exit(1)

    path = enrichment_path(domain, eq_id)
    header = f"--- {date.today().isoformat()} (enriching: {args.target}) ---\n"
    new_block = header + args.text.strip() + "\n\nSources:\n" + "\n".join(f"- {s}" for s in sources) + "\n\n"
    existing = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    # Read-modify-atomic-write instead of raw append mode -- append mode is
    # itself reasonably safe (it never truncates existing content), but this
    # keeps every write in the tool going through the same atomic path rather
    # than having one write mode be the exception.
    atomic_write_text(path, existing + new_block)

    q = load_json(ENRICH_QUEUE_PATH, {'pending': [], 'processed': []})
    q['pending'] = [item for item in q['pending'] if not (item['ref'] == args.ref and item['target'] == args.target)]
    q['processed'].append({'ref': args.ref, 'target': args.target, 'date': date.today().isoformat()})
    save_json(ENRICH_QUEUE_PATH, q)
    print(f"Appended enrichment for {args.ref} [{args.target}] ({len(sources)} source(s)).")


def cmd_add_equation(args):
    if args.json == '-':
        raw = sys.stdin.read()
    else:
        with open(args.json, encoding='utf-8') as f:
            raw = f.read()
    eq = json.loads(raw)

    missing = [f for f in REQUIRED_FIELDS if f not in eq]
    if missing:
        print(f"ERROR: missing required fields: {missing}")
        sys.exit(1)

    domain_slug = args.domain or slugify(eq['domain'])
    ddir = os.path.join(TAXONOMY_DIR, domain_slug)
    os.makedirs(ddir, exist_ok=True)
    target = os.path.join(ddir, f"{eq['id']}.json")
    if os.path.exists(target):
        print(f"ERROR: {domain_slug}/{eq['id']} already exists.")
        sys.exit(1)

    eq.setdefault('source', 'ai_generated')
    eq.setdefault('added', date.today().isoformat())
    save_json(target, eq)
    print(f"Added {domain_slug}/{eq['id']}.")


def cmd_stats(args):
    eqs = all_equations()
    with_text = 0
    with_insight = 0
    for eq in eqs:
        txt_path, insight_path = state_paths(eq['_domain_slug'], eq['id'])
        if os.path.exists(txt_path) and open(txt_path, encoding='utf-8').read().strip():
            with_text += 1
        if os.path.exists(insight_path) and open(insight_path, encoding='utf-8').read().strip():
            with_insight += 1
    q = load_json(QUEUE_PATH, {'pending': [], 'processed': []})
    eq = load_json(ENRICH_QUEUE_PATH, {'pending': [], 'processed': []})
    print(f"Total equations   : {len(eqs)}")
    print(f"With generated text: {with_text}")
    print(f"With AI insight    : {with_insight}")
    print(f"AI queue pending   : {len(q['pending'])}")
    print(f"AI queue processed : {len(q['processed'])}")
    print(f"Enrichment pending : {len(eq['pending'])}")
    print(f"Enrichment done    : {len(eq['processed'])}")

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)

    sub.add_parser('domains')

    sp = sub.add_parser('list')
    sp.add_argument('--domain', help='domain slug to filter by')

    sp = sub.add_parser('show')
    sp.add_argument('ref', help='<domain_slug>/<id>')

    sp = sub.add_parser('queue')
    sp.add_argument('ref', help='<domain_slug>/<id>')

    sub.add_parser('pending')

    sp = sub.add_parser('insight')
    sp.add_argument('ref', help='<domain_slug>/<id>')
    sp.add_argument('--text', required=True)
    sp.add_argument('--sources', required=True, help='comma-separated URLs')

    sp = sub.add_parser('add-equation')
    sp.add_argument('domain', help='domain slug (created if new)')
    sp.add_argument('--json', required=True, help='path to a JSON file, or - for stdin')

    sub.add_parser('enrich-pending')

    sp = sub.add_parser('enrich')
    sp.add_argument('ref', help='<domain_slug>/<id>')
    sp.add_argument('--target', required=True, choices=['thought', 'description'])
    sp.add_argument('--text', required=True)
    sp.add_argument('--sources', required=True, help='comma-separated URLs')

    sub.add_parser('stats')

    args = p.parse_args()
    {
        'domains':        cmd_domains,
        'list':           cmd_list,
        'show':           cmd_show,
        'queue':          cmd_queue,
        'pending':        cmd_pending,
        'insight':        cmd_insight,
        'add-equation':   cmd_add_equation,
        'enrich-pending': cmd_enrich_pending,
        'enrich':         cmd_enrich,
        'stats':          cmd_stats,
    }[args.cmd](args)


if __name__ == '__main__':
    main()
