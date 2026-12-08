# Symbolic Fast — Operational Brief

## What this is
A Generative Heuristic Engine — not a flashcard app, not a quiz, never
correctness-checked. Flash an equation, write what seeing it sparks — not a
comment about the equation, an unfiltered capture of whatever it activates —
instead of solving it. Writing instead of solving is what lets this go fast
(target: ~50 equations/day): the mechanism is volume and repetition of the
generative act itself, building a map of what's out there so equations carry
less cognitive load when they show up in real papers. Breadth is deliberate,
not a compromise — depth finds individual patterns, breadth builds a
meta-level sense of patterns-of-patterns. 34 seed equations across 8 domains
(one nested: Fermi Equations under Quantum Mechanics). Claude acts as the
slow-pass: reads what got generated and adds — history, motivating problems,
papers, connections — never grades or validates it. See `PROJECT_NOTES.md`
for the full reasoning and the corrections this went through — read it
before assuming this works like any education/review app you already know.

## Start the server
```
cd C:\Users\nathan37\Desktop\Symbolic_Fast
python server.py
# Access: http://localhost:5000  or  http://<LAN-IP>:5000
```

## Files
```
taxonomy/<domain_slug>/[<sub_domain_slug>/]<id>.json  — one equation per file, folders can nest
state_vectors/<domain_slug>/<id>.txt              — generated text, autosaved
state_vectors/<domain_slug>/<id>_insights.txt      — deep insight (from `insight`, no length ceiling)
state_vectors/<domain_slug>/<id>_enrichment.txt     — lighter targeted additions (from `enrich`, appended)
ai_queue.json           — equations queued for a deep insight pass
enrichment_queue.json    — (ref, target) pairs marked for a lighter, targeted addition
session.json             — last domain filter / position / shuffle state
prompts.json             — saved prompt library, incl. "enrichment-philosophy" — read this
vendor/katex/            — vendored KaTeX (no CDN, zero-latency render)
```

## Fast Pass UI (index.html)
- Arrow keys navigate, pace is entirely yours — nothing auto-advances unless you
  turn on the auto-advance checkbox (Space toggles it on/off).
- Generation canvas autosaves 1.5s after you stop typing, and flushes immediately
  on navigation so nothing is lost.
- The context panel (top-left, fixed) is always visible, not a toggle — the
  description, an editable Deep Insight box, and Enrichment log all live
  there. Nothing here is an "answer" to gate behind friction.
- If the equation has a name, it's a link — opens a Wikipedia search for it
  in a new tab (search, not a guessed direct URL, so it never 404s on a
  wrong guess) for cognitive anchoring and further reading.
- Description is editable — hover for the pencil icon, or just click into
  the text. Overwrite it with a richer version yourself (e.g. pasted from
  Wikipedia) any time; autosaves like everything else.
- Deep Insight is yours to write in directly (papers, further reading, your
  own notes) — same autosave pattern as the canvas. The AI slow-pass writes
  to the same file via `insight`, so either can populate it.
- Queue (Q) marks the current equation for a deep insight pass from Claude —
  additive, no length ceiling, follows genuine connections rather than padding.
- The small arrow (⟶) next to the canvas and next to the description are a
  lighter version of the same thing, targeted at one specific zone (your
  thought, or the description) instead of the whole equation. Deliberately
  near-invisible until hovered or marked. Toggle again to unmark. Whatever
  gets written shows up under "Enrichment" in the context panel.
- Neither of these is a review. Nothing here ever tells you if you were right.

## symbolic_fetch.py — the slow pass
```
python symbolic_fetch.py domains
python symbolic_fetch.py list [--domain SLUG]
python symbolic_fetch.py show <domain_slug>/<id>

python symbolic_fetch.py queue <domain_slug>/<id>
python symbolic_fetch.py pending
python symbolic_fetch.py insight <domain_slug>/<id> --text "..." --sources "url1,url2"

python symbolic_fetch.py enrich-pending
python symbolic_fetch.py enrich <domain_slug>/<id> --target thought|description --text "..." --sources "url1,url2"

python symbolic_fetch.py add-equation <domain_slug> --json path.json   (or --json - for stdin)
python symbolic_fetch.py stats
```

## Workflow
1. Nathan flashes through equations, writes what each one sparks, checks
   context (C) whenever he wants — no gating, nothing withheld as an
   "answer." Queues (Q) anything worth a deep pass, or marks (⟶) a specific
   thread worth a lighter addition later.
2. In a Claude Code session: `python symbolic_fetch.py pending` for deep
   passes, `enrich-pending` for lighter marks. Read `prompts.json`'s
   "enrichment-philosophy" entry first. For each, actually search (arXiv,
   Math StackExchange, textbooks, history of science) — never write from
   memory.
3. `insight` writes a deep, additive response — motivating problem, papers,
   real connections, no length ceiling, follows the material rather than
   padding to a target length. `enrich` appends a lighter, dated, targeted
   block instead — never overwrites, since marks accumulate as a real log.
   Both require `--sources`. Neither is a grade or a correctness verdict —
   if Nathan's framing points at something real even without the right
   vocabulary yet, say what it's pointing at, don't just correct it.
4. If a structural gap or a natural next equation surfaced while grounding,
   `add-equation` appends it to the relevant domain folder (creating a new
   one if needed).

## Equation schema
```json
{
  "id": "navier_stokes_momentum",
  "name": "Navier-Stokes Equations (Momentum)",
  "latex": "...",
  "domain": "Fluid Dynamics",
  "difficulty": 3,
  "description": "flat, unstructured prose — origin/motivating problem and what it looks like structurally",
  "source": "seed",
  "added": "2026-07-09"
}
```
`name` is the standard/common name, shown prominently in the UI for
cognitive anchoring — omit it entirely if the equation genuinely has no
standard name, don't invent one.
No structured sub-fields (no "Gestalt Identity" / "Visual Fingerprint" /
"Intuition Trap" headers — that schema existed early on and was rejected as
pretentious) — deliberately flat prose. Add structure back only if actually
needed after real use, not preemptively.

## Domains can nest — increase resolution when you actually want to
`taxonomy/` folders can go arbitrarily deep, e.g.
`taxonomy/quantum_mechanics/fermi_equations/fermi_golden_rule.json`. Picking a
domain filter in the UI (or `--domain` in the CLI) rolls up everything nested
under it, so filtering on `quantum_mechanics` still includes `fermi_equations`.
When you nest, the `domain` field must be the full breadcrumb, ">"-separated,
one segment per folder level: `"Quantum Mechanics > Fermi Equations"`. Refs
everywhere (`state_vectors/`, queue files, CLI args) are just the full slash
path: `quantum_mechanics/fermi_equations/fermi_golden_rule`.

## Sourcing content instead of writing from memory
Real sources worth pulling from before hand-writing more equations — full
detail and an important negative finding (no large labeled-equation dataset
actually exists) in `PROJECT_NOTES.md`'s Source Catalog. Short list:
Wikipedia's "List of equations in X" pages, Wikidata property P2534
("defining formula"), AI-Feynman via SRBench (cavalab.org/srbench),
theoria-dataset (GitHub, sympy-verified derivations), DRMF, PINNacle, The
Well. None carry the `description` field — every one is a "what equations
exist / what's the correct LaTeX" source, not a drop-in importer.

## Contextual equation retrieval

`coactivation-index.json` is a generated, compact read-only projection of the canonical `taxonomy/` records for Intelligence OS. Regenerate with `python scripts/build_coactivation_index.py`; a GitHub workflow also regenerates it when taxonomy files change. Do not edit the generated index manually. Optional `concept_refs` on a canonical equation are fully qualified persistent glossary IDs (for example `FKEN.Kami_Library:robot-t-0128`). They express consequential conceptual/application relationships, not equivalence or universal applicability. Prefer existing equation names and descriptions; add references only where lexical retrieval misses a useful connection. No duplicate glossary or changes to the fast-pass interaction or state-vector files.
