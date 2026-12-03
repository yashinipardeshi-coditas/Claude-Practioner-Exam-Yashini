# skills.md – IncidentHub

Project skills live in `.claude/skills/<name>/SKILL.md`. Invoke one by typing `/<name>`.

## Skills

| Skill | Invoke | Purpose |
|-------|--------|---------|
| milestone | `/milestone` | Runs the per-milestone loop from `PLAN.md`: tests first, implement, `pytest`, tick the milestone, session export, commit. |

## Why only one skill

Domain knowledge already lives in `requirements.md`, `ARCHITECTURE.md` and `CLAUDE.md`. A skill only covers the one thing repeated every milestone, so the session export (`sessions/sessN.md`) is not forgotten.

## Adding a skill

Add one only for a procedure repeated across tasks. Create `.claude/skills/<name>/SKILL.md` with `name` and `description` frontmatter, keep it short, and list it in the table above.
