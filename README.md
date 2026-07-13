# Symbolic Fast

A **Generative Heuristic Engine** — not a flashcard app, not a quiz, never
correctness-checked. Flash an equation, write what seeing it sparks —
unfiltered, not a comment about the equation, not an attempt to solve it —
then optionally check its context. Speed and volume across many equations
build breadth-of-pattern-recognition the same way depth-first problem
solving builds depth; they are different, complementary capabilities, not
substitutes for each other. Claude acts as a slow-pass: reads what got
generated and adds real, sourced connections — history, motivating
problems, papers — never grades or validates it.

## Before touching this project — read these first, in order

**If you are an AI agent (or a human) resuming work on this project,
stop and read these two files in full before writing any code.** This is
not optional preamble — both files exist specifically because earlier
sessions got the mental model wrong (more than once) and had to correct
course, and the corrections are the load-bearing part, not the history.

1. **[`PROJECT_NOTES.md`](PROJECT_NOTES.md)** — the *why*, and the full
   record of what got corrected during the build and why. Read this
   first, always. It documents the actual mental model (not a
   flashcard/quiz/review tool), the reasoning behind every architectural
   decision, a list of rejected approaches that should not be
   rebuilt without Nathan explicitly asking again, and a "Resolved — do
   not re-litigate" section.
2. **[`SYSTEM.md`](SYSTEM.md)** — the quick operational reference: how to
   start the server, the file layout, the CLI command reference, and the
   equation JSON schema.
3. **[`first_prompt.txt`](first_prompt.txt)** — the founding spec, in
   Nathan's own words.

Skipping straight to the code without these will very likely reproduce
mistakes that have already been made and corrected once — see
`PROJECT_NOTES.md`'s "Rejected approaches" and "Resolved" sections
specifically before proposing a new feature or schema change.

## Quick start

```bash
git clone https://github.com/JadanPoll/Symbolic_Fast.git
cd Symbolic_Fast
pip install -r requirements.txt
python server.py
# Access: http://localhost:5000  or  http://<LAN-IP>:5000
```

No database, no build step — `server.py` reads the `taxonomy/` and
`state_vectors/` directories directly off disk on every request.

## What's in here

```
taxonomy/<domain>/[<sub_domain>/]<id>.json   one equation per file, real history/sourcing in `description`
state_vectors/<domain>/<id>.txt              Nathan's captured thoughts per equation, autosaved
state_vectors/<domain>/<id>_insights.txt      deep AI insight pass (`insight` command)
state_vectors/<domain>/<id>_enrichment.txt    lighter targeted AI additions (`enrich` command), append-only
index.html                                    single-file frontend, vendored KaTeX, no CDN
server.py                                     Flask backend
symbolic_fetch.py                             CLI for the AI slow-pass (see SYSTEM.md for full command reference)
prompts.json                                  saved prompt library, incl. "enrichment-philosophy" — read before running insight/enrich
```

Current corpus size drifts as equations get added — run
`python symbolic_fetch.py stats` for the live count rather than trusting
a number written here.

## For the AI slow-pass specifically

`symbolic_fetch.py insight` and `enrich` require `--sources` and are
meant to be grounded in real research (arXiv, Math StackExchange,
textbooks, Wikipedia, actual history of science), never written from
memory. Read `prompts.json`'s `enrichment-philosophy` entry before
running either command — it is neither a review nor a correctness check,
purely additive.
