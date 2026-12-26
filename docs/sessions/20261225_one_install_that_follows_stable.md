# Session: One Install That Follows `stable`

**Date**: 2026-12-24 to 2026-12-25 (Nidhogg)
**Branch**: main, with `topic/armory-stable` merged and deleted
**Tags**: #session #doctrine #infra #agents #completed

**Implements**: CONOP ARMORY, decisions D3 and D4 as changed on 2026-12-25 ([conop_armory_template_fixes_and_pull_channel.md](../plans/conop_armory_template_fixes_and_pull_channel.md))
**References**: [the gate review](../reviews/20261225_armory_stable_gate.md). The review of the rollout names private repos and sits in the ledger
**Follows**: [20261223_the_fleet_takes_the_plugin.md](20261223_the_fleet_takes_the_plugin.md)

---

## Summary

This machine now has one install of the `sop` plugin where it had fifteen. It follows the `stable` branch and updates itself. Work on `main` reaches nobody until `stable` moves, and `stable` moves only on the user's word. Each of the fifteen repos took one small local commit. None was pushed.

## Work Completed

### The update path

- `scripts/setup_machine.sh` sets a machine up in one run, and can run again.
- `docs/propagation-protocol.md` holds the release and undo commands. Tests run them as written against a local hub.
- `/session-start` prints the commit the plugin runs, and says when a repo blocks its own update.

### What the tests in a throwaway home showed

- A repo's own marketplace entry stops the automatic update. All fifteen had one. Removing it was the reason to touch them again.
- An install left inside one repo wins over the machine's and stays at its old commit.
- The update follows `stable` back as well as forward, so an undo needs nothing on any machine.

### What the reviews caught

- The undo first written in the script would have left all fifteen repos with no commands.
- A line `owed.sh` printed could have dropped a repo's unsaved settings.
- The release commands failed in zsh, and on a second release in one day.
- The lead caught one the reviews had not: the branch audit in `using-topic-branches` called `stable` safe to delete.

## Claims

| Claim | State | Evidence |
|---|---|---|
| `stable` exists and equals `main` at the first release | deployed | `git ls-remote origin` → both at `21f1a02`, with tag `release-20261225-2042` |
| This machine has one install, on `stable` | deployed | `jq -r '.plugins["sop@tacsop"][] \| "\(.scope) \(.version)"'` over the install record → one line, `user 21f1a0238350` |
| Each of the fifteen repos gets the house style once, and a folder that never asked gets none | observed | one session in each against a stand-in model that logs what it is sent → 1 copy and the `sop:` names in all 15; 0 in the scratch folder |
| The switch changed no file in any repo | tested | commit, settings and uncommitted files hashed before and after → identical, 15 of 15 |
| The per-repo commit left the user's uncommitted files alone | tested | the same hashes before and after → identical, 15 of 15 |
| A session says so when the plugin is missing | observed | a scratch repo with the new `CLAUDE.md` line and no install → 3 of 3 models said it. Quiet in 3 of 3 repos that have it |
| The hub's suite passes | tested | 1343 collected at `4f55638`: 1339 passed and 4 skipped, with and without `CI=true`. Three of the skips need zsh; they passed under zsh 5.9 |
| This machine takes a release by itself | observed | `stable` moved from `21f1a02` to `e390455`; three ordinary sessions opened, no update command run → the install record read `user e3904556a771` 57 s after they started, and a new session's `/sop:session-start` ran from that commit's folder |
| The script works on macOS and on Windows | written | UNVERIFIED: neither is here. A reviewer ran it under bash 3.2.57 on Linux |

Overclaims the user caught this session: 0

Overclaims a reviewer caught this session: 1

The first commit's message gave a 640 s watch that its log does not hold.

## Key Decisions

| Decision | By | Why |
|---|---|---|
| One install per machine, one `stable` branch | the user | The goal as stated on 2026-12-24 |
| Automatic updates on | the user, on the lead's advice | `stable` is the control point; two commands per machine per release is what gets forgotten |
| Off by default on the machine, on in each repo's settings | the lead | Repos that still hold copies, and the excluded one, get nothing |
| No repo names the source or the branch | the lead | One address to change, on the machine. `proposer` preferred the entry in each repo |
| The `git -C` ask rule needs a flag | the lead, on two reviews | It stopped ordinary commits |

## Next Steps

1. The user looks at the fifteen repos and pushes the right ones.
2. Each other machine pulls this repo and runs `scripts/setup_machine.sh`.
3. The three repos with a waiting `topic/sop-plugin` branch need the ledger's `follow_stable.py` after the merge.
