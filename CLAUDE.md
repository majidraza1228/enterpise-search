# Enterprise Search: Claude Code context

The project rules live in `AGENTS.md` so that every coding agent follows the same ones.
This file imports it; edit rules in `AGENTS.md`, not here.

@AGENTS.md

## Claude Code only
- Guardrails in `AGENTS.md` are enforced by hooks in `.claude/hooks/` (wired in `.claude/settings.json`).
- Sub-agents (`planner`, `test-writer`, `builder`, `reviewer`) live in `.claude/agents/`.
- Slash commands (`/new-spec`, `/ship-ticket`) live in `.claude/commands/`.
- Always route clarifying questions through `node .claude/hooks/slack-ask.mjs "<question>"` rather than asking inline.
