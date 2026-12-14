# Session: Muninn Catches Up; a Blocked Connection Traced to a Host Firewall

**Date**: 2026-12-13 (Muninn)
**Branch**: main
**Tags**: #session #infrastructure #merge

**References**: [gaps.md](../gaps.md), rows G18 and G23; [tasks.md](../tasks.md)
**Follows**: [20261210_first_adoption_of_word_sized_graphics.md](20261210_first_adoption_of_word_sized_graphics.md)

---

## Summary

Muninn's checkout was one commit ahead of `origin/main` and 23 behind, stopped in a half-finished merge. This session finished that merge and a second one, so Muninn holds everything Nidhogg pushed through 2026-12-10. It also traced a connection fault between the two boxes to a host firewall on the receiving side. The details of that fault name addresses, so they stay outside this repo.

## Work Completed

### The merge

Two boxes had each filed a gap as G18: Muninn on 2026-11-09 (why the suite collects a different number of tests on two boxes), Nidhogg on 2026-11-22 (whether a person finds the notebooks' figures clear). Nidhogg's row is cited by two session docs and by `tasks.md`, and it came with G19 to G22. Muninn's row is cited by one session doc.

- Nidhogg's G18 keeps its number. Muninn's row is refiled as G23, and the row says so: it was G18 when filed, and [the 2026-11-09 session doc](20261109_skald_bootstrap_from_tacsop_and_storyport.md) still calls it G18. That doc is a record and was not rewritten.
- The first merge took `aad7c79`, the one already in progress. The second took `origin/main` at `db50422`. Each conflicted in `docs/gaps.md` only, on the same row.

The collision is the same break the fleet-ledger task names: a counter kept in a file is not safe against two machines working in parallel. Nothing was built for it here.

### The connection

SSH from one box to the other worked on the home network and timed out over the private overlay network, while ping over the overlay answered. Four attempts at a fix changed nothing, because each acted on a layer that was already working.

What settled it was a measurement on the receiving box: the operating system's own record of dropped packets names the filter that dropped each one, and every drop named a third-party firewall's filter. An explicit allow rule in that firewall fixed it. Setting the adapter's network type to trusted did not.

The lesson that travels: when ping passes and every TCP port times out on one adapter, read the drop record before changing any setting. It names the layer and the vendor in one step.

The full record (layout, each check and its output, the failed attempts, the rule that worked) is in the gitignored hold directory on Muninn, under `docs/design/hold/`. It is not in this repo and not on any other box.

## Claims

| Claim | State | Evidence |
|---|---|---|
| The gap register holds one row per ID after both merges | tested | `.venv/bin/pytest tests/unit/test_gaps.py -q` printed `31 passed` after the first resolution; the IDs then read G1 to G23 in order, each once, by `grep -oE '^\| G[0-9]+' docs/gaps.md` after the second |
| The hub suite passes on the merged tree on Muninn | tested | `.venv/bin/pytest -q` printed `742 passed, 1 warning`, run on the merged tree before merge commit `ac052d2` |
| The merge changed nothing in the register but the refiled row | tested | `git diff origin/main -- docs/gaps.md` showed one added line, the G23 row |
| No private term is in the commits this push carries | tested | Muninn has no private-term list, and `/pcc` check 7 first printed its WARN and did not run. Run again with Nidhogg's list of 6 terms, read over SSH into a temporary file and deleted after, it printed no FAIL line over the index and 3 unpushed commits, with this doc staged |
| The connection works over the overlay network | observed | An SSH command over that path returned the far box's hostname, run after the last change to either box's settings; the command and its output are in the private record |
| The firewall rule is scoped to SSH alone | UNVERIFIED: a second port opened with it, and the rule's scope was not read |

The push follows this doc's commit and is reported in the session's last message.

Overclaims the user caught this session: 0

Overclaims a reviewer caught this session: 0

## Next Steps

1. Narrow the firewall rule on the receiving box to the one port, then re-test from Muninn.
2. G23's collector, now that Muninn and Nidhogg can reach each other: `.venv/bin/pytest --co -q` on each box at the same commit, and a diff of the two lists.
3. Muninn gets its own private-term list at the usual path, so `/pcc` check 7 runs there without a second box. The user's call.
4. The order in `tasks.md`'s Focus stands. The 2026-12-10 docs name the next hub work: the existing figures against the display skill, the radar chart first, and the `code-reviewer` pass still owed on the sparkline module.
