# Session: The Fleet Takes the Plugin

**Date**: 2026-12-23, evening, into 2026-12-24 (Nidhogg)
**Branch**: main, with `topic/armory-fleet` and `topic/armory-close` merged and deleted
**Tags**: #session #doctrine #infra #agents #feature #completed

**Implements**: [opord_armory_fleet_migration.md](../plans/opord_armory_fleet_migration.md)
**References**: [the proposer's round](../plans/20261223_fleet_migration_proposal.md), and four reviews: [the outgoing updates](../reviews/20261223_outgoing_updates_review.md), [the order](../reviews/20261223_fleet_migration_order_review.md), [the gate](../reviews/20261223_armory_fleet_gate.md); the fourth, on each repo's own edits, is private and in the ledger
**Follows**: [20261222_armory_the_sop_plugin_goes_public.md](20261222_armory_the_sop_plugin_goes_public.md)

---

## Summary

Fifteen repos on this machine now draw the shared workflow from the `sop` plugin and hold no copy of it. The user asked for this in the evening, answered four questions, and handed over control until morning. Eight repos were left out, each for a stated reason. The hub's push channel is closed. Nothing but this hub was pushed.

## Work Completed

### Four rulings, before the start

The user ruled on pushing (this hub only), landing (one local merge per repo), the Claim Style hold (lifted, with the date logged per repo), and plugin scope (two more skills). They are F1 to F4 in the order.

### Reviews by the roster

- Three `code-reviewer` runs sorted every edited copy in 21 repos into hub text to drop and project text to keep.
- One reviewed the 20 sent entries and 11 drafts. One entry in twenty was fully carried by the plugin; 14 told a repo to copy or patch a file the plugin ships. Its checklist became `scripts/owed.sh`.
- One read the order as an adversary: 3 Critical. The live check would have run whole suites, hardware tests included.
- `proposer` offered eight simplifications. Four were adopted, one in part, and two declined. One, installing once per machine, was left to the user.
- One gated the hub branch: GO-WITH-FIXES, 1 Critical, 12 Warning. All were fixed but one Suggestion.

### The plugin fits repos it did not seed

- Each shared command and agent first reads `.claude/project/<its name>.md`.
- The audit hook reads `.claude/project/audit-paths`. Nine repos had pointed their copy elsewhere, and it would have gone quiet in them with no error.
- `/session-start` runs in a repo with no machine module, gap register, or upstream, and prints what the repo owes.
- Shared steps run the test command the repo's `CLAUDE.md` names.
- The four format documents are read from the plugin.

### What would have been lost without a live look

A plugin agent reads `.claude/agent-memory/sop-<agent>/`, not the old folder. A probe showed it before any repo moved. The migration copies the memory, and `sop:proposer` was seen to read it.

### The merges

Each repo was finished in its own worktree from one written brief, then compared with itself: its suite before and after with the network cut off, and a search for lines of its own that had vanished. One notebook in one repo quoted a task that had moved; its test caught it, and the citation was fixed.

### Stopped by the model's safeguards

The helper finishing two repos was stopped partway by an API error naming the model's safeguards. Its work is uncommitted and was not reviewed or used, and nobody redid it here. Those two checkouts are as they were.

## Claims

| Claim | State | Evidence |
|---|---|---|
| Fifteen repos have the plugin installed | deployed | `jq -r '.plugins["sop@tacsop"][].projectPath' ~/.claude/plugins/installed_plugins.json \| wc -l` → `15` |
| Each of the fifteen gets the house style once, from the plugin | observed | one `claude -p` session per repo, with every tool blocked → rule 4 quoted in all 15, one `Claim Style` or `Prose Style` section in each |
| `/sop:session-start` reaches its summary and uses the repo's notes | observed | run in 3 repos with tests, fetch, and pull blocked → all 3 reached Step 5; one ran the machine script and the render check only its notes name |
| A plugin agent reads the memory it had as a copied agent | observed | `sop:proposer` in one repo → named `agent-memory/sop-proposer/` and quoted its first two entries |
| No test got worse in a migrated repo | tested | each suite before and after, offline → 0 tests went from pass to anything else in 14 repos. The fifteenth has no suite this machine can run |
| No file a repo had uncommitted was changed | tested | `sha1sum` of each, before and after its merge → `other files ok`, 15 of 15 |
| Workflow files went from 815 to 170, and task lists from 326,085 to 114,665 bytes | tested | a count over each merge's parent and its checkout; agent memory and `lake-conventions` left out |
| The eight repos left out are as they were | tested | `git status` and the branch tip of the six that were touched at all → the same as at the start, less a new `topic/sop-plugin` branch in five; the other two were never opened for writing |
| The hub's suite passes | tested | the parallel runner on the tree staged for this commit → see the commit that carries this doc |
| The plugin's checks hold in zsh | written | UNVERIFIED here: zsh is not installed. The gate reviewer ran both checks in zsh 5.9 |
| The clones on other machines work after a pull | written | UNVERIFIED: not reachable from here. Each needs the two install commands first (gap G25) |
| An agent under evaluation cannot load the plugin | written | UNVERIFIED by a run. By reading, the harness strips `.claude/` and loads no settings |

Overclaims the user caught this session: 0

Overclaims a reviewer caught this session: 4

All four were in the order's Situation or design: 21 repos with unread notices (22), one repo with uncommitted work (4), a migrated repo no longer has a commands folder (7 keep one), and five repos with code outside `src/` (nine had moved their hook).

## Key Decisions

| Decision | By | Rationale |
|---|---|---|
| The pilot is every repo on this machine | the user | The end state is less distribution machinery, with this hub as the framework |
| A repo's own rules live in notes the shared file reads | the lead | A local command of the same name does not apply to the plugin's |
| Checks that read the repo, not a mark of what was sent | the lead, on two agents' advice | All 23 marks said "offered", and none said "done" |
| Install per repo, not once per machine | the lead | The other way edits the user's own settings and changes ruling D4 |
| Three finished branches are not merged | the lead | Each repo has a rule of its own that reserves that step |
| The ask rules are not spread | the lead | The user's ruling did not name them |

## Next Steps

1. The user reads the ledger (`docs/design/hold/armory-ledger/README.md`, not in git), looks at the fifteen merges, and pushes the ones that are right. The case notebooks held since 2026-11-17 sit in the same unpushed commits.
2. On each other machine: run the two install commands in each clone after it pulls (gap G25).
3. The four rulings in `docs/tasks.md`, P1.
4. On or after 2027-01-23: read what each repo had to add back, and rule on the channel.
