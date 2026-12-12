@../AGENTS.md

# specs/ rules

- One file per ticket: `TASK-NNN-kebab-slug.md`, copied from `_template.md`. Keep front-matter valid.
- Acceptance criteria are Given/When/Then, numbered `AC1..ACn`, each testable by `httpx.AsyncClient`.
- Scope "Out" is mandatory.
- Stage ownership: humans or `/new-spec` write Problem..Non-functional; `planner` writes Design and
  Implementation plan; `builder` ticks AC boxes; `reviewer` writes Review notes.
- Status flow: `ready → planned → in_progress → in_review → done`.
