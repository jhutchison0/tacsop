# Glossary

One term, one definition. Add this project's own terms as they recur.

## Work

- **Task**: One person, one session, one clear action, listed in `docs/tasks.md`.
- **TCS**: Task, Condition, Standard: a task spec with pass or fail criteria.
- **CONOP**: A plan with design decisions and parallel tracks, in `docs/plans/`.
- **OPORD**: A plan that carries out a decided strategy in waves, in `docs/plans/`.
- **Wave**: A unit of parallel work inside a CONOP or OPORD, with its own exit criterion.
- **Phase**: A roadmap milestone, listed under `build_phases` in `config/project.yaml`.
- **Pillar**: A design principle of this project, listed in `docs/design/pillars.md`.

## Agents

- **Agent**: A worker with its own context, scope, and model.
- **Skill**: Guidance that loads when its description matches the work.
- **Command**: A sequence of steps that you start by typing its name.
- **Plugin**: The package that supplies this repo's skills, commands, agents, and hooks.

## Records

- **Focus**: The `## Focus` section of `docs/tasks.md`: the next steps in order.
- **Gap Register**: `docs/gaps.md`, what nobody can see yet and the decision each gap blocks.
- **Session Doc**: The dated record of one session, in `docs/sessions/`.
- **Review**: An agent's written findings, in `docs/reviews/`.
- **ADR**: A record of one decision that is hard to reverse, in `docs/adr/`.

## Checks

- **PCC**: Pre-Code Check, the pass or fail list run before a push.
- **PCI**: Pre-Code Inspection, a review shaped by what changed.
- **SITREP**: A status report for people outside the session.
