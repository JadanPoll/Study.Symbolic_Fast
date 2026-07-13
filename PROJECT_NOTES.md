# Symbolic Fast — Project Notes

**Whenever `index.html`'s JavaScript is edited, tell Nathan explicitly and
prominently to reload his open tab — don't just fix the file and move on.**
Learned the hard way on 2026-07-10: several JS fixes were shipped and
documented as done, but the running browser tab kept executing the old
pre-fix code for the rest of the session (a page reload is required to load
new JS; editing the file on disk does nothing to an already-open tab),
causing real, repeated, live data corruption in files that the fixes were
specifically supposed to prevent. See "Real cross-equation data corruption"
below for the full incident. Fixing code without flagging that a reload is
required is not actually fixing it for the user. A **plain** reload is
sufficient now (see "No-cache headers" below) — a hard-refresh was only
ever a workaround for unspecified caching behavior that's since been fixed
at the root; don't over-instruct Nathan to hard-refresh out of habit once
that's true.

**Read this file first in any new session, before touching code.** `SYSTEM.md`
is the quick operational reference. This file is the *why*, and — just as
important — the record of what got corrected during the build and why the
correction happened. An earlier version of this file itself encoded a wrong
mental model (flashcard/quiz/reveal/review framing) that Nathan had to
correct twice. Read the corrections below as load-bearing, not as history.

## What this actually is

A "Generative Heuristic Engine" (Nathan's term, from `first_prompt.txt` —
read that file too). In Nathan's own words, corrected across several rounds
of this project's build (2026-07-09):

> "this is not a flashcards tool. this is a tool that is meant to grow with
> me as i read research papers and start to recognize what i need to improve
> my fundamental intuition more directly. its not about correctness, its
> about building up the feel, forcing you to think, reducing the cognitive
> load your brain is under when encountering equations in research papers."

> "this is not about tacitness, the idea is i should see far more problems
> very quickly. this will force my brain to expand in terms of knowing whats
> out there. me writing my thoughts instead of solving everything allows me
> to be faster, improve over time."

> "im not commenting on the equation, im thinking out what seeing the
> equation itself enriches in my neural pathways."

> "the maximum gain is when its as frictionless and as least artificial as
> possible. thats why open ended. we dont want to force cognitive patterns
> on well established stuff."

The mechanic: flash an equation, capture whatever it sparks — unfiltered,
not a comment about the equation, not an attempt to explain or solve it —
then optionally check its context. Speed and volume are the actual
mechanism, not a constraint to work around. Depth finds individual patterns;
breadth builds a meta-level sense of *patterns of patterns* — a distinct,
not-reducible-to-depth capability. Never gamified, never scored, never a
quiz with a right answer.

## The three-part model

Three things, not two, and they're not interchangeable:

1. **Description** — the equation's origin/context: what problem or question
   motivated its discovery or invention, what it looks like structurally.
   Lives in `taxonomy/.../<id>.json`'s `description` field. Shown in the
   **context panel** (`C` key) — not called "reveal," because nothing is
   being revealed as an answer. There's no puzzle being resolved, so there's
   no reason to gate this behind friction, delay, or a "did you try first"
   requirement.
2. **Thoughts** — Nathan's own free-text capture of what the equation itself
   sparks. Lives in `state_vectors/.../<id>.txt`, autosaved, overwritten (no
   session history — MathNet's precedent, see below). This is the one
   surface that must stay maximally unconstrained: no prompts, no forced
   choice, no structure imposed by the tool, ever — see "Rejected
   approaches."
3. **Enrichment** — the LLM's response to (1) and/or (2). *Not a review, not
   a critique, not a correctness check.* Purely additive: motivating
   problem, papers worth reading, historical context, real connections —
   redirecting, not grading. Two depths, not two different philosophies:
   - **Deep** (`insight` command, `ai_queue.json`, `Q` key) — whole-equation,
     no length ceiling, follows genuine connections as far as they go.
   - **Light** (`enrich` command, `enrichment_queue.json`, the ⟶ mark) —
     targeted at one specific zone (the description, or Nathan's own
     thought), appended, dated, accumulates as a real log over time.
   Both write to disk, both require `--sources`, neither ever produces a
   verdict on whether Nathan was "right." See `prompts.json`'s
   `enrichment-philosophy` entry — read it before running `insight` or
   `enrich`.

## The MathNet case study — read the actual files, not this summary

Nathan pointed to `D:\Machine0\MIT_Mathnet\notes\` as the working precedent
for what "genuine LLM engagement with real thought" means to him. Read
`00vz.txt`/`00vz_insights.txt` and `03yh.txt`/`03yh_insights.txt` directly —
this summary is not a substitute. What's actually in there:

- **Rough work** (`03yh.txt`) is raw, real-time mathematical exploration on a
  hard competition-style number theory problem — five-plus hours of genuine
  struggle, full of self-correction ("wait, everything I'm doing above is
  near completely wrong!"), false starts, and occasional short Claude
  interjections that Nathan **copy-pastes in manually when stuck** — there
  is no live API integration, no mid-thought auto-response. This matters:
  an earlier draft of this file assumed live interleaving and that was
  wrong; MathNet's actual pattern is the same two-phase (work, then
  consult) shape Symbolic Fast already uses, not a different one.
- **Insights** (`03yh_insights.txt`) is a full research-grade debrief: THE
  RESULT, THE ARCHITECTURE (frameworks the work actually executed vs.
  gestured-at-but-abandoned vs. entirely absent but structurally relevant —
  Vieta jumping, infinite descent, Pell equations, Markov trees, cluster
  algebras, Dedekind sums, the Lagrange spectrum), THE MAPPING (a precise
  taxonomy of each error — "costly mistake" vs. "domain error" vs.
  "over-constraint" — applied to specific lines), THE OPERATIONAL CORE
  (multiple complete alternative proofs), THE ROADS NOT TAKEN (every
  abandoned direction, why it didn't close), THE FRONTIER (established vs.
  explicitly-labeled-speculative connections to open research), THE NEXT
  PROBLEM (a genuine harder unsolved generalization), and a closing
  self-critique. Footer: *"Sources: Gemini (cold), Claude (cold), DeepSeek
  (cold) — responses synthesized by taking verified contributions from each
  and discarding inflation."*

**What this does and doesn't imply for Symbolic Fast**, per Nathan's direct
correction after this was raised as a concern: this depth is *not* something
Symbolic Fast's enrichment needs to match, and it is *not* earned by how
much Nathan wrote. MathNet's problems are hours of dense struggle on one
correctness-critical research problem; Symbolic Fast is seconds per item
across many equations, never correctness-critical. Nathan's own words: the
enrichment is "the additive result of what an LLM thinks of my thoughts on a
particular equation... problems the equation was trying to solve, papers to
read, the history behind it" — richness comes from what the LLM itself adds
(real research, on its own), not from mining depth out of a necessarily thin
input. Similarly, the cold multi-model synthesis technique exists in MathNet
specifically to defend a *correctness*-critical result against hallucination
— since Symbolic Fast is never correctness-checked, that specific technique
doesn't transfer; the single-model + required-sources guardrail already
built is the right-sized version of "don't hallucinate" for this context.

The debrief's structure (frameworks-executed / abandoned / never-attempted,
roads-not-taken, established-vs-speculative) is still a genuinely good
*shape* to borrow if a particular `insight` ever has enough real material to
support it — just not a bar every enrichment needs to clear.

## Architecture — decisions and why

### Domain-isolated, nested folders — not a monolithic taxonomy.json
`taxonomy/<domain_slug>/[<sub_domain_slug>/]<id>.json` — one JSON file per
equation. First draft used a single flat `taxonomy.json` array, justified by
Part 3's literal phrase "not a monolithic database." Nathan corrected this —
neither reference project actually does that (MathNet stores 27,817
problems in *one* parquet file; ProofWiki stores *one* `graph_nodes.json`).
The per-file-per-domain structure exists specifically so `ls
taxonomy/<domain>/` shows Nathan exactly what's missing and lets him add
directly — that's the real justification.

Domains **nest to arbitrary depth** (e.g.
`taxonomy/quantum_mechanics/fermi_equations/fermi_golden_rule.json`) — added
for the concrete case "I might want quantum mechanics but later want all of
Fermi's equations in there." A domain filter rolls up everything nested
under it via prefix match on `_domain_slug`. When nesting, the `domain`
field must be the full ">"-separated breadcrumb matching folder depth — this
is how `/api/domains` derives both node existence and rolled-up counts
without a separate manifest file (deliberately avoided — one more file to
keep in sync).

### Flat `description` field — not a 4-field schema
Original build had four labeled fields (Gestalt Identity / Visual
Fingerprint / Core Tension / Intuition Trap), lifted directly from
`first_prompt.txt` Part 5. Nathan rejected this as pretentious, asked for
flat prose: "as i use it i will know naturally what to add." All seed
equations were rewritten as connected prose, not label-stripped
concatenation. **Do not reintroduce structured sub-fields without Nathan
explicitly asking.**

A second correction landed on *content emphasis*, not just format: the
original flat description still leaned on a "how a novice misreads this"
framing — quiz/gotcha-coded. Corrected to prioritize origin and motivating
problem: what question or problem forced this equation into existence,
historically. `prompts.json`'s `fast-pass-schema` entry has the current
wording.

### Two companion files per equation, both append-vs-overwrite deliberately
`state_vectors/<domain>/<id>.txt` (Nathan's thought, **overwritten** on
autosave — mirrors MathNet's `notes/<pid>.txt`, single current draft, no
session history) and two enrichment outputs:
- `<id>_insights.txt` — deep enrichment (`insight`/`queue`), **overwritten**
  (one current deep pass).
- `<id>_enrichment.txt` — light enrichment (`enrich`/mark), **append-only**,
  each block dated and tagged with which zone triggered it — because marks
  can recur over time and shouldn't erase earlier ones.

### "Reveal" was wrong twice over — corrected to "context"
Earlier UI called the description-display action "Reveal breakdown,"
importing a flashcard flip-the-card frame. Wrong on two axes: (a) it implies
an "answer" being checked against, when nothing here is ever graded, and (b)
it undersold the content — origin and motivating context, not a correctness
check. Renamed throughout (button, DOM ids, JS variables, footer hint) to
"Show context" / `#context-panel` / `els.contextPanel`, keybinding changed
from `R` to `C`. Similarly, "Queue for AI review" was wrong — "review"
implies grading. Renamed to "Queue for deep insight." If either word
("reveal" or "review") resurfaces anywhere in code, comments, or copy,
that's a regression to a corrected mental model, not a stylistic choice.

### Canvas placeholder wording matters and was corrected
Original: *"the physical sensation, the structural anomaly, your
low-resolution hypothesis of what this is doing"* — the last clause leans
toward commentary/explanation. Corrected to *"what does seeing this spark —
the physical sensation, the structural anomaly, whatever fires, unfiltered"*
— every word in the UI that's visible every single time either matches the
"unfiltered activation, not commentary" model or actively works against it.
There is no neutral copy here.

### KaTeX, vendored, not CDN
Copied from `C:\Users\nathan37\Desktop\OSDev\visualizations\console\vendor\katex\`
(already trimmed to the needed font subset) rather than downloaded fresh.
KaTeX over MathJax specifically because KaTeX is synchronous — MathJax's
async rendering is the wrong tradeoff for a zero-latency flash UI.

### Light theme
Nathan's stated reasoning: "a clean background is more forcing to the
brain" — a cognitive-load argument, not aesthetic preference. Don't revert
without that reasoning being explicitly overridden.

### Bug fixed 2026-07-09: missing `<!DOCTYPE html>`
First shipped `index.html` had no doctype → quirks mode → KaTeX refuses to
render in quirks mode. Fixed with a full HTML5 skeleton. If "Render error:
KaTeX doesn't work in quirks mode" ever reappears, check the doctype is
still the literal first bytes of the file before anything else.

### Bug fixed 2026-07-09: stale `gestalt` field references after flattening
When the 4-field schema was flattened to `description`, two call sites in
`symbolic_fetch.py` (`cmd_list`, `cmd_pending`) still referenced
`eq['gestalt']['standard_name']`, which would `KeyError` on every equation.
Fixed to reference `description`. Lesson: a schema migration script rewrote
the data files correctly but grepping the *codebase* for the old field name
afterward is what actually caught the bug — do that sweep every time a
schema changes, don't assume the migration script's success implies no
other call sites reference the old shape.

### `name` field added 2026-07-09: it was silently dropped during flattening
When the 4-field schema was flattened to `description`, the equation's
standard/common name (previously `gestalt.standard_name`) was dropped
entirely rather than preserved as its own field — a real content-loss bug,
not just a display gap. Nathan asked for it back explicitly: "if there is a
name, i would appreciate seeing it... that gives me cognitive anchoring."
Added `name` as a top-level, optional field, migrated back into all 34
existing equations, shown prominently above the equation (reserved
`min-height` so layout doesn't jump for the rare equation without one).
Lesson: when flattening/migrating a schema, enumerate what each old field
was actually *for* before discarding it — `standard_name` had a real,
distinct purpose (anchoring) that `description` doesn't substitute for, even
though both are "identity-ish" information.

### Named equations link out to Wikipedia — search URL, not a guessed direct link
Clicking an equation's name (when it has one) opens
`https://en.wikipedia.org/w/index.php?search=<name>` in a new tab — a search
URL, not a direct `/wiki/<Title>` guess. Deliberate: Wikipedia's search
auto-redirects to the exact article on an unambiguous match (behaves like a
direct link in practice for well-known equations) but never risks a
confidently-wrong 404 or landing on an unrelated page the way a guessed
title slug could. Opens in a real new tab (`target="_blank"`), not embedded,
specifically so Nathan's Glasp highlighting extension works on it — an
iframe or in-page fetch would break that.

### Context panel is now always visible, fixed top-left — not a toggle
Originally a toggle panel (the corrected-from-"reveal" `Show context`
button). Nathan asked for it to "automatically show at top left" — there's
no answer being withheld, so gating it behind a click was always slightly
inconsistent with the "reveal was wrong" correction, just not fully carried
through. Now `position: fixed; top left`, always rendered, no button/keybind
to show it. The canvas naturally ended up directly below the equation as a
side effect of removing the panel from the normal document flow — not a
separate layout change.

### Deep Insight is now editable by Nathan directly, not AI-only
Nathan: "our insights box is for like genuine insights like papers and
further reading etc... i want to be able to add/edit it as i do my own
research too." `#f-insight` changed from a read-only `<p>` to a `<textarea>`
with the same 1.5s-debounce autosave pattern as the canvas, POSTing to a
newly-added `POST /api/insight/<domain>/<id>` route (previously GET-only —
only the CLI's `insight` command could write this file). No `--sources`
requirement on this path — that guardrail exists specifically to keep an AI
from writing ungrounded claims; it was never a rule about what Nathan
himself is allowed to write. Both the CLI and the browser write the same
file with the same overwrite semantics, so either can populate it and the
other will see the update.

### Description is now editable by Nathan directly too (2026-07-10)
Same reasoning as Deep Insight, applied to `description`: Nathan wants to
overwrite a thin AI-written description with a richer one he finds himself
(concretely: pasting in the fuller Wikipedia definition of Fermi's golden
rule in place of the terser seeded version). Unlike insight/enrichment,
`description` lives in `taxonomy/<domain>/<id>.json`, not `state_vectors/` —
editing it means rewriting one field of the equation's taxonomy file, not a
companion file. New route: `POST /api/description/<domain>/<id>`, rewrites
only the `description` key, preserves every other field and their order.
First version made `#f-description` an always-present borderless textarea —
wrong: Nathan correctly pointed out an always-live textarea leaks browser
chrome (spellcheck squiggles, a resize handle/scrollbar) even when not being
edited, which a plain paragraph never would. Corrected to a real two-element
toggle: `#f-description` (a `<p>`, visible by default, genuinely read-only)
and `#f-description-edit` (a `<textarea spellcheck="false">`, hidden until
needed). Clicking the pencil (`#edit-description`) swaps to the textarea and
focuses it; blurring away saves and swaps back to the paragraph. An
`editingDescription` boolean gates the `beforeunload` beacon specifically —
without it, sendBeacon would fire the *edit* textarea's value (empty unless
currently mid-edit) on every tab close and silently blank the real
description. Same debounce-autosave/flush-on-nav treatment as canvas and
insight otherwise. One thing specific to this field: `/api/deck`
returns the full equation list once per domain-filter change, so the
in-memory `deck[index].description` has to be mutated locally on save too —
otherwise navigating away and back to the same equation later in the same
session (without a reload) would show the stale pre-edit text even though
the file on disk is correct. `find_equation`, a dead function that predated
this, was replaced with a `taxonomy_path` helper matching the existing
`state_paths` pattern rather than resurrected as-is (it had the same
un-split-domain-slug bug pattern already fixed elsewhere).

### Two real concurrency bugs found and fixed 2026-07-09
Nathan asked directly: "is there a risk the thoughts box and/or insight are
out of sync" when navigating between equations. Checked rather than
reassured — both risks were real:
1. **Stale fetch race.** `show()` fires four fetches (state, insight, marks,
   enrichment) per equation with no guard against a *slow* response from a
   *previous* equation resolving *after* a newer `show()` call already
   rendered the next one — the old equation's content could silently
   overwrite the new equation's just-rendered UI. Fixed with a generation
   counter (`renderGen`): each `show()` call captures its own generation
   number, and after the fetches resolve, discards the results if a newer
   `show()` has since started. This is the general fix — it also covers
   `show()` being invoked from domain-filter changes and shuffle-toggle, not
   just arrow-key navigation.
2. **Unreliable unload save.** `beforeunload` called `flushSave()` as a
   plain `fetch()`, which is not guaranteed to complete before the browser
   actually unloads the page — closing the tab quickly enough could silently
   drop the last <1.5s of typing. Fixed with `navigator.sendBeacon()`,
   designed specifically to survive page unload, for both the canvas and the
   insight textarea.

### Two more real persistence gaps found and fixed 2026-07-10
Nathan asked again, this time about description editing specifically: "is
there a problem where i might manually update the description but it might
not persist." Traced the actual code path rather than reassuring — found two
real, related gaps, both now fixed:
1. **Shuffle toggle skipped the flush.** `domainFilter`'s change handler
   explicitly flushes canvas/insight/description before reloading the deck;
   `shuffle`'s change handler didn't. If shuffle was toggled while a
   debounced save was still pending (within the 1.5s window), `index` and
   `deck` get replaced before the old timer fires — the stale save then
   writes to whatever equation ends up at the *new* index 0, and the actual
   unsaved edit is silently lost. Description was accidentally safer than
   canvas/insight here (clicking the checkbox blurs the edit textarea first,
   which flushes immediately via `stopEditDescription`) — but that was
   incidental, relying on browser event ordering rather than anything the
   code guaranteed. Fixed by making `shuffle`'s handler flush all three
   first, matching `domainFilter`.
2. **No error handling on any save path.** All three flush functions did a
   bare `fetch()` with no `.ok` check and no `catch` — a failed POST (server
   restarted mid-edit, a network hiccup) failed completely silently. The UI
   would show nothing wrong, and the edit would just not be on disk. Fixed
   by wrapping each in try/catch, checking `res.ok`, and surfacing failures
   via the existing save-status indicator (`els.saveState`) instead of
   swallowing them. Genuinely retries on the next edit or the next
   navigation attempt (both call the same flush functions again), so the
   message says so.

### Three more real bugs, found by Nathan asking pointed questions in sequence (2026-07-10)
Each of these was found by actually tracing the code after a specific
question, not by guessing and reassuring:
1. **"is there a problem where things don't sync if i move forward/backward/
   autoplay"** → `setInterval` doesn't wait for its callback (`nav()`) to
   finish before scheduling the next tick. If a `nav()` cycle ever takes
   longer than the configured autoplay interval, the next tick fires while
   the previous one is still in flight, both read the same stale `index`,
   and you get a double-advance that silently skips an equation. Fixed with
   a `navInFlight` boolean guard in `nav()` — a re-entrant call while one is
   already running simply no-ops instead of overlapping. This is a
   *different* mechanism from the `renderGen` guard (which prevents a stale
   fetch from corrupting the *content* shown); this one prevents the
   overlapping navigation from starting in the first place.
2. **"my thoughts/description might actually be for the previously shown
   equation but showing on the next one instead"** → real, and specific to
   canvas and insight, not description. In `show()`, equation identity
   (name, latex, domain, **description**) all update synchronously and
   immediately — but canvas and insight only update after `Promise.all`'s
   four fetches resolve, several lines later. In the gap between those two
   points (however long the network round-trip takes), the screen showed
   the *new* equation's identity with the *previous* equation's leftover
   thought/insight text still sitting in the boxes. Fixed by clearing
   canvas/insight/marks/enrichment immediately, synchronously, alongside the
   identity fields — the transition is now old-content → blank →
   new-content, never old-equation-identity paired with wrong-equation
   thought text. Blank is honest; stale text looked like a real answer for
   the wrong equation.
3. **"rigorously make sure any errors are transparently loud, we absolutely
   abhor silent errors"** → audited every fetch call site in `index.html`.
   Found: `loadDomains`/`loadDeck`/`loadSession` had zero error handling
   (`await (await fetch(...)).json()` — any failure became an unhandled
   rejection visible only in devtools, and the page would just render
   blank with no explanation). `saveSession` was fire-and-forget with no
   error handling at all. `show()`'s four fetches had no `.ok` check.
   `toggleMark` optimistically flipped the UI *before* knowing if the save
   succeeded, with no rollback on failure. `queueBtn`'s handler showed
   "Queued ✓" regardless of whether the request actually succeeded.
   Server-side, `api_save_insight`/`api_save_description` used
   `request.get_json(silent=True) or {}`, which silently treated a
   malformed request body as `{}` and wrote an **empty string** over the
   real content — a genuine silent-data-loss path, not just a missing error
   message. Fixed comprehensively:
   - A `checkedFetch()` wrapper (throws on non-2xx) used everywhere instead
     of bare `fetch()`.
   - A real, visible error banner (`#error-banner`, red, top of page,
     explicit "Dismiss" button, does not auto-hide) — `showError(message)`
     is the single call every failure path routes through.
   - `window.onerror` / `window.onunhandledrejection` global listeners as a
     final safety net, so anything not explicitly wrapped still surfaces
     instead of vanishing into the console alone.
   - `toggleMark` now rolls back its optimistic UI change if the save fails.
   - Server-side: `data = request.get_json(silent=True); if data is None:
     return 400` — a malformed body now fails loudly (400, surfaced by
     `checkedFetch` as a visible error) instead of silently writing an
     empty string over real content. Verified directly: POSTing invalid
     JSON now returns 400 and the target file is confirmed untouched,
     where before this fix it would have been silently blanked.
   The existing small `els.saveState` text ("saving…"/"saved") is still
   used for routine, low-stakes autosave feedback — the banner is
   specifically for things that need to not be missed.

### THE root-cause bug: non-atomic writes, found via a real incident (2026-07-10)
Nathan reported real data loss: added content to Bayes' Theorem's Deep
Insight, returned later, found it empty. Investigation found the insight
file existed at exactly **0 bytes** — the key clue. A failed request would
leave the file untouched or missing; a 0-byte file means an *empty write
actually completed and landed on disk*, overwriting real content.

The mechanism: every write in the entire codebase used `open(path, 'w')`,
which **truncates the file to zero bytes immediately on open, before any
content is written**. This session involved dozens of server restarts (`
taskkill //F //PID ...` to pick up code changes) while Nathan had the app
open live in another tab. `taskkill //F` is a forceful kill with zero
graceful-shutdown grace period. If the server happened to be mid-write on
any file at the exact moment of a kill — entirely plausible given how often
restarts happened during active use — the target file is left at 0 bytes,
truncated but never rewritten. This is a **general vulnerability affecting
every single write path in the app** (canvas, insight, description-via-
JSON, all three queue/session JSON files), not something specific to
Deep Insight or to the client-side races found earlier in this session.

**Fixed at the root**, not patched per-symptom: `atomic_write_text()` (added
to both `server.py` and `symbolic_fetch.py`) writes to a temp file in the
same directory first, fsyncs it, then calls `os.replace()` (atomic on both
POSIX and Windows) to swap it into place. The target file is *always*
either fully the old content or fully the new content — there is no
truncated-and-incomplete state a kill can catch it in. Every raw
`open(path, 'w')` / `open(path, 'a')` in both files was converted to go
through this (`save_json`, `api_save_state`, `api_save_insight`,
`api_save_description`, `cmd_insight`, `cmd_enrich` — the last converted
from append-mode to read-then-atomic-write for consistency, since append
mode is reasonably safe on its own but there's no reason for one write path
to be the odd one out).

**Verified directly, not just reasoned about**: wrote a side-by-side test
(`scratchpad/test_atomic.py` from the session that fixed this — not part of
the shipped repo) that starts a subprocess writing a large file via each
pattern, force-kills it mid-write (`proc.kill()`, same as `taskkill //F`),
and checks what survives. Old pattern: 3400 bytes of real content collapsed
to 19 bytes. New pattern: 3400 bytes, completely untouched, after the
identical kill at the identical point. This is proof by demonstration, not
just proof by construction.

**Secondary fixes found during the same investigation:**
- `cmd_insight` and `cmd_enrich` (the CLI) never validated `--text` was
  non-empty before writing — the exact same empty-overwrite failure mode
  was independently reachable from the CLI side, not just the browser race.
  Both now reject an empty `--text` outright.
- Added a client-side last-line-of-defense guard in `flushInsightSave`/
  `flushDescriptionSave` (and the `beforeunload` sendBeacon path): each
  equation view records what was actually loaded from disk
  (`loadedInsightText`/`loadedDescriptionText`); if a save is ever about to
  write empty text over previously-non-empty content, it's refused and
  surfaced via `showError()` instead of silently proceeding. This exists
  *in addition to* the atomic-write fix, not instead of it — defense in
  depth against a failure mode whose root cause (the write itself) is now
  fixed, but whose *trigger* (some future client-side race) can't be proven
  impossible to ever reintroduce.
- `description` was the one field not re-fetched fresh on every equation
  view — `/api/deck` loads once per domain-filter change and Nathan's edits
  mutated the in-memory copy directly, but nothing re-confirmed it against
  disk on a plain revisit. Added `GET /api/equation/<domain>/<id>` and wired
  it into `show()`'s existing fetch batch: the equation still paints
  instantly from the cached `deck` snapshot (zero added latency), then this
  fetch silently corrects the description (and updates the in-memory `eq`
  object generally) if disk has since diverged — closing the "does the UI
  show what's actually persisted, especially across restarts" gap Nathan
  asked about directly. Name/latex/difficulty aren't currently re-rendered
  from this fresh fetch even though they're now fetched (no browser edit
  path touches them today, so it wasn't worth the extra DOM-update code
  yet) — the underlying `eq`/`deck[index]` object is fully up to date
  either way, so this is a display-only gap, not a data gap, if ever
  revisited.

**Practical implication for future sessions**: restarting the server is no
longer a data-loss risk regardless of timing, but it's still worth
restarting only when necessary rather than reflexively after every small
edit, simply because Nathan uses this app live, continuously, alongside
development sessions on it.

### Real cross-equation data corruption, live, confirming the diagnosis (2026-07-10)
Minutes after the atomic-write fix above, Nathan reported: viewing Logistic
Growth, but the canvas showed a thought he'd written for a *different*
equation (KKT Stationarity). Investigated by reading the files directly
rather than trusting the report alone — confirmed real, on-disk corruption,
not a display glitch: `logistic_growth.txt` was byte-identical to
`kkt_stationarity.txt`. A systematic scan (hash every non-empty
thought/insight/enrichment file, group by content hash, flag any hash
shared across more than one equation) found it was worse than the one
report: **`softmax_function.txt`** and **`softmax_function_insights.txt`**
also silently carried duplicated content (from KKT), and
**`eigenvalue_equation_insights.txt`** carried a duplicate of
**`rayleigh_quotient_insights.txt`**'s content. All were cleared, keeping
whichever file the content actually matched by subject matter (verified by
reading each, not guessed) and clearing the other as the erroneous copy.
`softmax_function.txt`'s *original* content (it had real content before —
confirmed by its early appearance in `stats` output long before this
incident) was overwritten and is not recoverable.

Timestamps on the duplicated pairs were ~2 seconds apart — matching the
autoplay interval exactly — strongly suggesting the mechanism was the
overlapping-`nav()`-during-autoplay race, and the canvas/insight fields
failing to clear between transitions, both bugs already found and fixed
earlier in this same session (`navInFlight` guard, clear-fields-immediately
fix). That match is the important finding: **the fixes were already correct
on disk, but Nathan's browser tab had been open continuously and was still
running the pre-fix JavaScript** — a code fix on disk does nothing for an
already-loaded page until it's reloaded. Confirmed live, not just inferred:
after clearing `logistic_growth.txt`, it was re-corrupted with the *same*
KKT content again minutes later, before any refresh had happened — direct,
real-time proof the bug was still actively executing.

**Takeaway, now stated at the top of this file**: shipping a JS fix and
telling Nathan "verified working" without explicitly telling him to
hard-refresh is not actually shipping the fix to him — it's shipping it to
the file. Say "refresh now" every time, loudly, not as an aside.

### Optimistic concurrency control — multi-tab/multi-window staleness (2026-07-10)
Nathan's own proposal, immediately after the corruption incident above:
prevent a *forgotten, still-open* tab/window from overwriting newer content
with whatever it loaded a long time ago, "maybe by using hashing on recency
of page load." That's the standard fix for this class of problem
(optimistic concurrency control, the same idea behind HTTP `ETag`/`If-Match`)
and it's what got built, not a simplified version of it.

Mechanism: `content_hash(text)` (sha256, truncated to 16 hex chars — plenty
of collision resistance for this purpose, kept short since it's just an
equality check, not a security boundary) is computed server-side.
`GET /api/state`, `GET /api/insight`, and `GET /api/equation` (which now
carries `_description_hash`) each return the hash of what's actually on
disk *at that moment*. Every corresponding `POST` now *requires*
`expected_hash` in the body — the server recomputes the current on-disk
hash and 400s if the field is missing, 409s if it doesn't match, and only
writes on an exact match. A 409 response body includes `current_text` and
`current_hash` so the client could in principle show the other version,
though the shipped behavior is simpler: refuse the write, tell Nathan
clearly via the error banner exactly what happened and that his local edit
was *not* discarded, and adopt the server's current hash going forward so
the *next* save attempt is checked against real current truth instead of
looping on the same stale comparison forever. It deliberately does **not**
auto-merge or silently adopt either version — that would just move the
silent-overwrite risk from the stale tab to the reconciliation logic.

The CLI (`symbolic_fetch.py`) is unaffected by design — it writes files
directly, bypassing the HTTP layer entirely, so there's no "loaded hash" to
compare. This means a CLI write *will* correctly trigger a 409 for a stale
browser tab that later tries to save over it — the protection extends to
CLI-vs-browser races too, not just browser-vs-browser, which is the correct
scope (anything that changes the file after a given tab last read it should
count).

`beforeunload`'s `sendBeacon` calls needed the same `expected_hash` added —
easy to miss, since a beacon with a missing/wrong hash now just silently
400s or 409s with no way to surface that (sendBeacon has no response
handling by design). A conflicting save during tab-close silently not
saving is the correct behavior here, just worth knowing it's silent by
necessity in that one specific moment, not an oversight.

**Verified directly, not just by construction**: simulated two tabs via
curl — "Tab A" loads a hash, saves successfully; "Tab B," still holding the
pre-save hash, attempts to save and gets a real 409; the file on disk is
confirmed to hold Tab A's content, untouched by Tab B's attempt.

### Server-side frontend-version gate — stronger than client-side polling (2026-07-10)
Immediately after the concurrency fix above, Nathan pushed further: don't
just have the client warn itself it's stale (a stale client can't be
trusted to police itself, by definition) — "gate the API requests on
version validation" server-side, and derive the version from a hash of the
frontend's own content rather than a manually-bumped counter ("one would
likely forget to actually update the version"). Both refinements changed
the design from what would have been shipped otherwise.

Mechanism: `frontend_version()` in `server.py` hashes `index.html`'s current
bytes on disk (sha256, truncated to 16 hex chars) fresh on every call — no
manual bumping, any real edit changes the hash automatically. The `/` route
now reads the file, injects this hash into a `const FRONTEND_VERSION = "…"`
placeholder, and serves the result — so the page always knows precisely
which version it was actually given, no separate fetch-after-load race
window. Every mutating endpoint (`state`, `insight`, `description`, `marks`,
`queue`, `session` — all six POST routes, not just the three with content
hashes) now requires `frontend_version` in the body via a shared
`require_current_frontend()` gate, and returns **426 Upgrade Required** —
the HTTP status that exists specifically for "you must upgrade before this
can be fulfilled" — on any mismatch. This is strictly stronger than the
per-content `expected_hash` check: that one only catches an actual content
collision; this one catches *any* stale frontend touching *any* mutating
endpoint, even ones (like session-position saves) that don't have their own
conflict semantics.

Client-side: on a 426, `checkedFetch`/`saveWithConflictCheck` call
`showStaleVersionBlock()` — a separate, deliberately non-dismissible amber
banner (`#stale-banner`, distinct from the dismissible red `#error-banner`)
with a one-click Reload button, sets a `staleVersionBlocked` flag that makes
`nav()` a no-op (so navigating — which is what triggers most saves — simply
stops working rather than continuing to fail save after save), and stops
autoplay so it doesn't keep silently firing no-op ticks. `beforeunload`'s
three `sendBeacon` calls also carry `frontend_version` now — a beacon
missing it would 426 and be silently dropped, same non-reporting
limitation as the earlier `expected_hash` addition to those same calls.

**Verified directly**: fetched `/` and extracted the real injected hash;
confirmed a save with no `frontend_version` 426s, a save with a wrong/stale
one 426s, and a save with the actual current hash succeeds — with the file
on disk confirmed untouched by both rejected attempts.

This closes the loop the corruption incident opened: client-side race →
fixed (`navInFlight`, clear-fields-immediately); non-atomic writes → fixed
(`atomic_write_text`); one tab overwriting another's newer content → fixed
(`expected_hash`/409); a stale tab being able to touch the API at all →
fixed (`frontend_version`/426, this section).

### No-cache headers — the frontend-version gate was only as good as "refresh actually reaches the server" (2026-07-10)
Nathan's next question, and it landed on something real: "are there places
where page caching would cause genuine issues?" Checked rather than assumed
— `curl -D -` against both `/` and `/api/deck` showed **zero**
Cache-Control/ETag/Expires/Last-Modified headers being sent at all. That's
not "caching is off," it's "caching behavior is completely unspecified,"
left to whatever heuristic each browser happens to apply to a header-less
response. This directly undermined the frontend-version gate shipped
immediately before it: the entire mechanism assumes a reload reaches the
server and gets the current `index.html` with the current injected hash —
if the browser instead heuristically served a cached copy, "just reload"
would silently do nothing, the page would still carry the old
`FRONTEND_VERSION`, and every save would keep 426ing with no way out except
knowing to hard-refresh specifically, which nothing in the UI was
guaranteed to make necessary-or-sufficient.

Fixed with a single `@app.after_request` hook applied globally: every
response gets `Cache-Control: no-store, no-cache, must-revalidate` +
`Pragma: no-cache` + `Expires: 0`, **except** `/vendor/*` (KaTeX assets),
which deliberately keep Flask's own default conditional-GET caching since
they're vendored once and never change — no reason to pay a re-fetch cost
for those on every load. Verified directly: re-curled both routes after the
fix, confirmed the headers are actually present, confirmed `/vendor/katex/`
still gets its own separate `ETag`/`Last-Modified` caching, untouched.

**Practical effect**: a plain reload (F5 / Ctrl+R / the in-app "Reload Now"
button, which just calls `location.reload()`) is now *guaranteed* to reach
the server and get the current version — hard-refresh (Ctrl+Shift+R) is no
longer a special requirement, it was only ever compensating for this gap.
Don't over-instruct Nathan to hard-refresh out of habit now that the actual
root cause (unspecified caching) is fixed.

## Rejected approaches — don't rebuild these without new justification

- **Spaced-repetition scheduling (FSRS/SM-2).** Cut as premature (FSRS
  degrades to SM-2-like behavior under ~1,000 reviews/card, won't be hit
  soon) but more fundamentally as a category error: "we aren't memorizing.
  we are forcing my mind to be generative and into tension." Repetition here
  is the mechanism (repeated generative exposure → intuition), not something
  to schedule optimally. Don't add scheduling algorithms speculatively.
- **A `links`/graph schema between equations.** Proposed to operationalize
  "connective tissue," cut as unrequested complexity ahead of real usage. If
  revisited: ProofWiki's own project notes document a real failure mode —
  merging "prerequisite" edges with "loose see-also" edges exploded
  transitive closure to thousands of nodes within 2-3 hops. Keep `kind:
  prerequisite` and `kind: analogy` structurally separate from the start if
  this is ever rebuilt (independently corroborated by KnowTeX, a 2026 paper,
  arxiv.org/html/2601.15294v1, via the identical dashed/solid edge
  distinction).
- **Rotating micro-prompts in the generation canvas** ("what's it
  balancing?" etc.). Originally cut as unrequested scaffolding ("fluff").
  On reflection this was cut for a *deeper* reason than simplicity: any
  imposed structure doesn't just add friction, it contaminates the actual
  signal being captured (unfiltered neural activation, not a response to a
  question). This is a harder constraint than "keep it simple" — it means
  no future feature should inject structure into the canvas, ever, no
  matter how well-motivated by learning-science research.
- **Forced-choice / rapid matching interaction** (proposed as an
  alternative to free-text generation, modeled on Kellman et al.'s
  Perceptual Learning Modules research). Explicitly and strongly rejected:
  "that is dumb respectfully... multiple choice wont get you there. it pats
  you on the back thinking you can." Nathan is optimizing for genuinely
  getting better at hard problems, not for a validated-feeling proxy task.
  Real free generation, reviewed by a real LLM (see MathNet case study
  above), is the correct mechanism and was already built correctly — this
  was a proposal to replace something working with something worse.
- **Cold multi-model synthesis** (Gemini + Claude + DeepSeek, independently,
  cross-validated) for the enrichment pipeline. This is Nathan's real
  technique, used in MathNet — but it exists there to defend a
  *correctness-critical* result. Symbolic Fast is never correctness-checked,
  so the technique doesn't transfer. Single-model + required-sources is the
  right-sized guardrail here.
- **Live, mid-thought AI interleaving** during the fast-pass canvas. Never
  actually built, and turned out to not even be what MathNet does (Nathan
  copy-pastes Claude's responses in manually, no live integration) — the
  premise that MathNet's pattern was "live" was simply wrong. Two-phase
  (frictionless generation now, async enrichment later) is correct and
  matches Nathan's actual working precedent, not a compromise from it.
- **Span-level text selection for enrichment marks.** Considered, decided
  against in favor of whole-zone marking (one mark for the whole canvas
  as it currently reads, one for the whole description) — simpler, no
  span-anchoring-through-edits problem.
- **A per-equation manifest/registry file** for the domain tree. Rejected in
  favor of deriving the tree from the equations themselves.

## Full file layout

```
first_prompt.txt              — founding spec, read this too
SYSTEM.md                     — quick operational reference
PROJECT_NOTES.md              — this file

taxonomy/<domain>/[<sub>/]<id>.json   — one equation per file; schema below
state_vectors/<domain>/<id>.txt              — Nathan's thought, overwritten
state_vectors/<domain>/<id>_insights.txt      — deep enrichment, overwritten
state_vectors/<domain>/<id>_enrichment.txt     — light enrichment, appended

ai_queue.json           — {"pending": ["<domain>/<id>", ...], "processed": [...]}
enrichment_queue.json    — {"pending": [{"ref": "<domain>/<id>", "target": "thought"|"description"}], "processed": [...]}
session.json             — {"domain_filter": slug|null, "index": int, "shuffle": bool}
prompts.json             — saved prompts, incl. "enrichment-philosophy" — read before running insight/enrich

server.py           — Flask backend, reads taxonomy off disk every request (no caching)
symbolic_fetch.py    — CLI for the Claude-Code-driven slow pass
index.html            — single-file frontend (inline CSS/JS), light theme
vendor/katex/          — vendored KaTeX (copied from the OSDev project, not downloaded)
```

### Equation JSON schema
```json
{
  "id": "navier_stokes_momentum",
  "name": "Navier-Stokes Equations (Momentum)",
  "latex": "...",
  "domain": "Fluid Dynamics",
  "difficulty": 3,
  "description": "flat prose — origin/motivating problem, what it looks like structurally",
  "source": "seed" | "ai_generated",
  "added": "2026-07-09"
}
```
`name` (added 2026-07-09, after Nathan asked to see the equation's name for
cognitive anchoring — it had been dropped entirely when the old
`gestalt.standard_name` field was flattened away) is the standard/common
name, shown prominently in the UI right above the equation. Optional — omit
it if the equation genuinely has no standard name, never invent one just to
fill the field. `difficulty` (1-5) is currently **display-only** — doesn't
affect ordering or pacing. Honest gap, not hidden functionality.

## API surface (server.py)
Every POST route requires `frontend_version` in the body (hash of
`index.html`'s current bytes — see the frontend-version-gate section above)
and returns 426 on any mismatch. Omitted from each line below for brevity.
```
GET  /                                        index.html, with FRONTEND_VERSION injected
GET  /vendor/<path:filename>                  vendored KaTeX assets

GET  /api/domains                             domain tree, rolled-up counts
GET  /api/deck?domain=<slug>                  equation list, prefix-matches nested domains
GET  /api/equation/<path:domain>/<id>         single equation fresh off disk, incl. "_description_hash"
POST /api/description/<path:domain>/<id>      body {"text", "expected_hash"} — 409 on hash mismatch (stale tab)

GET  /api/state/<path:domain>/<id>            {"text": "...", "hash": "..."}
POST /api/state/<path:domain>/<id>            body {"text", "expected_hash"} — 409 on hash mismatch (stale tab)

GET  /api/insight/<path:domain>/<id>          {"text": "...", "hash": "..."}   (deep insight, editable by Nathan or the CLI)
POST /api/insight/<path:domain>/<id>          body {"text", "expected_hash"} — 409 on mismatch; no sources required (browser-side write)
POST /api/queue/<path:domain>/<id>            add to ai_queue.json pending

GET  /api/marks/<path:domain>/<id>            {"thought": bool, "description": bool}
POST /api/marks/<path:domain>/<id>            body {"target": "thought"|"description", "marked": bool}
GET  /api/enrichment/<path:domain>/<id>       {"text": "..."} (full appended log, light enrichment)

GET  /api/session   POST /api/session
GET  /api/prompts
```

## symbolic_fetch.py command reference
```
domains                                          tree with rolled-up counts
list [--domain SLUG]
show <domain>/<id>

queue <domain>/<id>                              deep-insight queue
pending
insight <domain>/<id> --text T --sources URLS    requires >=1 source; overwrites; no length ceiling

enrich-pending                                    light-enrichment queue
enrich <domain>/<id> --target thought|description --text T --sources URLS
                                                   requires >=1 source; appends, dated

add-equation <domain_slug> --json PATH|-          auto-creates domain folder if new
stats
```

## Source catalog — everywhere useful equation data might come from

Compiled across two research passes (2026-07-09). None of these carry the
`description` field — every one is a "what equations exist / what's the
correct LaTeX" source, not a drop-in importer.

**Actually usable now, high confidence:**
- **Wikipedia "List of equations in X"** — classical mechanics,
  electromagnetism, quantum mechanics, fluid mechanics, gravitation,
  photonics, nuclear/particle physics. Already domain-sorted almost exactly
  onto this project's folder structure.
- **Wikipedia "List of scientific equations named after people"** — direct
  match for the "Fermi's equations" style of request.
- **Wikidata property P2534 ("defining formula")** — ~5,000 structured
  equation items, SPARQL-queryable at query.wikidata.org. Broadest labeled
  source found, generic/uneven quality (community-edited).
- **AI-Feynman / Feynman Symbolic Regression Database** (Udrescu & Tegmark,
  MIT, *Science Advances* 2020) — ~119-120 named physics equations. Pull
  from the living version, **SRBench** (cavalab.org/srbench), not the
  static 2020 MIT page — Feynman (119) + Strogatz (14) actively maintained.
- **theoria-dataset** (github.com/theoria-dataset/theoria-dataset, CC-BY
  4.0) — small (27 entries, growing, young project as of 2026-07) but the
  closest architectural cousin: one JSON file per physics result,
  arXiv-category domains, full derivations, *and* a sympy script per entry
  that programmatically verifies the derivation — a technique this
  project's enrichment doesn't do (AI-asserted, not machine-verified).
  Formulas in AsciiMath, needs conversion.
- **DRMF** (NIST Digital Repository of Mathematical Formulae, Cohl et al.
  2014) — DLMF's semantically-tagged sibling.
- **DLMF** — rigorous, huge (10,000+ formulas), mostly special-function
  *definitions* (Bessel, gamma, hypergeometric), not conceptually-framed
  named equations. Good for a dedicated "Special Functions" domain, not
  general-purpose filler.

**Exist, lower direct value:**
- **piushorn/wikipedia-latex-formulas-319k** (HuggingFace) — 319k raw
  formulas, unlabeled by name/concept.
- **NTCIR-12 MathIR corpus** (~30-60M formulas) — a retrieval benchmark
  corpus, not named/described equations.
- **PINNacle** (NeurIPS 2024) and **The Well** (Polymathic AI, Dec 2024,
  15TB, 16 physical systems) — rigorously documented governing-equation
  catalogs from the PINN/PDE-foundation-model research wave. Narrow in
  equation *count* (~20-30 distinct PDE families each), each
  precision-specified across many variants — useful only if a specific
  domain wants that kind of deep, multi-variant treatment.
- **UGPhysics, PHYBench, PhysReason** (2025 LLM physics-reasoning
  benchmarks) — problem-benchmarks; equations are embedded inside problems,
  not the atomic unit.

**Important negative finding — don't re-search for this:** there is no
large, cleanly-labeled, named-equation-to-concept dataset at real scale. The
group actually trying to build one (Schubotz/Cohl/Gipp, "Formula Concept
Discovery and Recognition," 2023, arxiv.org/abs/2303.01994) reports 68%
precision/recall automatically linking arXiv/Wikipedia formulas to Wikidata
concepts — acknowledged open problem, not a solved resource. What got vast
either avoided labeling (raw corpora above) or avoided breadth
(PINN/foundation-model simulation data: terabytes around a few dozen
equations). Named-equation labeling stayed small because it's bottlenecked
on per-equation human (or LLM) judgment — what this project's
`insight`/`enrich` already does by design.

**Prior art for the mechanic itself:**
- Arcavi's "symbol sense" (1994, 2005) — matches Part 1's Gestalt Recognition.
- DragonBox + Concrete-Representational-Abstract literature — validates
  structure-before-syntax generally.
- Kellman, Massey & Son's Perceptual Learning Modules (2010) — real,
  peer-reviewed evidence that rapid perceptual exposure builds pattern
  recognition and transfers to fluency. **Its actual methodology is rapid
  forced-choice/matching trials, which Nathan explicitly rejected as a
  mechanic for this tool** (see Rejected Approaches) — cited here as prior
  art for the *goal*, not as a design template.
- Inglis & Alcock (2012, eye-tracking) — experts scan logical/structural
  flow when reading proofs, novices fixate on surface symbols. Real
  evidence for "reduce cognitive load reading papers" as a coherent target.
- Sweller's cognitive load theory / schema chunking — automaticity forms
  through repeated exposure to *recurring structural elements*, which may
  matter more than repeated exposure to the same whole named equations
  (raised as an open question below, not resolved).
- Existing LaTeX+spaced-repetition flashcard tools (`eudoxia0/hashcards`,
  `Ginseng`, `b-k/flashcards`) confirm flashcard+LaTeX is well-trodden; none
  combine it with generate-before-context or LLM-enriched curriculum growth.

## Resolved — do not re-litigate these

- **Breadth vs. depth.** Deliberate, not an accident or a risk. Depth finds
  individual patterns; breadth builds meta-level pattern-of-patterns
  recognition. This tool is deliberately on the breadth side.
- **"Reveal"/friction/session-gating for the context panel.** Dissolved by
  the "reveal" correction itself — there's no answer being withheld, so
  there's nothing to gate. Context should stay one keypress away, always.
- **Repeat-exposure "contamination."** Not a bug — repetition of the
  generative act is the actual mechanism. Don't build anything to detect or
  manage "have you seen this before."
- **Domain-isolated vs. interleaved practice.** No decision rule needed —
  Nathan self-directs which mode he's in. Not a problem to solve for him.
- **Multi-representation (diagrams, graphs, numeric examples).**
  Acknowledged as genuinely valuable (Nathan: "probably your most valuable
  insight") but explicitly deferred — throughput (~50/day) and generation
  cost/redundancy of bulk LLM image generation make it not worth building
  now. Revisit only if Nathan raises it again.
- **Whether thin fast-pass input can support rich enrichment.** Not a
  structural cap — enrichment richness comes from what the LLM itself
  researches and adds (papers, history, motivating problems), not from
  mining depth out of Nathan's necessarily-short generated text.
- **Live AI interleaving during the fast pass.** Confirmed not wanted, and
  confirmed not even what MathNet actually does.
- **Multi-model cold-synthesis for enrichment.** Confirmed not needed — that
  technique defends correctness-critical results, and nothing here is
  correctness-checked.

## Still genuinely open

1. **No confirmed success criterion.** One candidate was proposed and not
   yet confirmed or rejected by Nathan: since MathNet's own debriefs already
   categorize errors ("domain error," "translation failure," etc.) and flag
   organic-rediscovery moments, a testable signal would be whether *future*
   MathNet-style deep-work debriefs show fewer translation-failures and more
   organic-rediscovery in domains Nathan has been flashing here. Don't
   assume this is settled — ask before treating it as the metric.
2. **Single representation only (symbolic/LaTeX).** Deferred, not resolved
   — see above. If revisited, the cost/throughput tradeoff is the real
   constraint to solve, not whether it's valuable (it is).
3. **`difficulty` is decorative.** Doesn't affect pacing/ordering yet.
   Minor, not urgent.
4. **Whether "Enrichment" needed a literal schema/file change or just a
   framing correction.** Implemented as the latter — the existing two-file,
   two-queue structure (deep `insight` / light `enrich`) was kept, only the
   language and philosophy around it were corrected (never a review, always
   additive). This was this session's interpretation of "I guess we should
   add a third thing" — worth explicitly re-confirming with Nathan if a
   future session, or Nathan himself, feels the current two-mechanism
   structure doesn't actually match what he meant.

## If continuing in a new session

1. Read this file, then `SYSTEM.md`, then skim `first_prompt.txt`. If you
   have time, read the actual MathNet note files referenced above directly
   — don't rely on the summary here.
2. Check `python symbolic_fetch.py stats` for current corpus size and
   pending-queue state before assuming anything.
3. Grep for "reveal" and "review" in the codebase before writing anything —
   both words represent corrected mental models and should not reappear.
4. Don't reintroduce anything under "Rejected approaches" without Nathan
   explicitly asking again.
5. Don't re-run the dataset research in "Source catalog" — done twice,
   thoroughly.
6. The "Still genuinely open" items are real — surface them again if a
   conversation heads toward extending the tool in a way that depends on an
   answer to one of them, rather than silently picking one.
