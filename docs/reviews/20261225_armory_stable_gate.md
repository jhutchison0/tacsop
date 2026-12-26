# Review: Gate on the First Stable Release

**Author**: code-reviewer
**Date**: 2026-12-25
**Type**: Code review
**Reviewed**: `git show 918282b` on `topic/armory-stable`, against `main` at `6b857cf`.
**Method**: the real Claude Code 2.1.355 in throwaway homes, with a local copy of the hub in place of GitHub. The real home was read and never written.

## Verdict

**GO-WITH-FIXES: 1 Critical, 9 Warning, 7 Suggestion.**

The design holds. On a machine like this one, the script does what it says. Fix C1, W1, and W2 before `stable` is pushed. C1 is one line of text that tells a person to discard their own unsaved settings. W1 is the release command itself, which fails in zsh. W2 lets the script report success while a repo stays on its old release. The rest can follow in the next release.

**What held.**

- Two repos that still carry the old marketplace entry, with the script started from inside one of them: two project installs became one user install on `stable`, and both settings files stayed as they were.
- A repo with unsaved edits in `.claude/settings.json` kept them byte for byte.
- A settings file that was empty, absent, or a link came through whole. One with comments was refused with nothing changed.
- A second run ended in the same state.
- Both scripts ran under bash 3.2.57, built here from source.
- The README's "take one now" command moved a machine to the new commit.

`Evidence:` the suite at `918282b` → unit `1302 passed, 1 skipped`, integration `22 passed`; the same with `CI=true`.
`Evidence:` the 15 project installs recorded on this machine → every folder has its settings file, none has unsaved settings, and the user's settings have no `tacsop` entry. So none of the cases in C1, W2, and W3 is waiting here tonight.

---

## Critical

### C1. The fix that `owed.sh` prints for `install` discards unsaved settings, and git cannot bring them back

`scripts/owed.sh`, the `install` line. It says to run `claude plugin uninstall ... --scope project`, "then `git restore .claude/settings.json`". `git restore` throws away every unsaved edit in that file, not only the line the uninstall removed. The script `setup_machine.sh` avoids this by copying the file first; the printed advice does not.

The advice also assumes that the machine has its own install. Where it has none, the repo is left with no plugin at all.

The reach is narrow: the line prints only in a repo whose own install is at this release or later (see S6). But the plugin carries the words to every repo, and an agent will follow them as written.

`Evidence:` a repo with `"env": {"MINE": "uncommitted"}` in its settings, both commands run as printed → the file is back to `{"enabledPlugins":{"sop@tacsop":true}}` and the edit is gone. Installs left: 0. The next session listed 0 `sop:` names.

**Fix**: name the script that already does it safely.

```bash
owe install "run the hub's scripts/setup_machine.sh, https://github.com/jhutchison0/tacsop#set-up-a-machine; this copy hides the machine's own and never updates" \
```

`Evidence:` with this change in a scratch clone → `tests/unit/test_owed.py` passes.

---

## Warning

**W1. The release block fails in zsh, and a second release on one day stops.** `docs/propagation-protocol.md`, step 3. zsh is the macOS default. There, `"$new:r..."` means "`$new` without its file extension", so the branch name loses its first letter. In the first two cases below nothing is released; the last two leave something false behind.

| Case | Result |
|---|---|
| The block in zsh 5.9 | `src refspec 4348133efs/heads/stable does not match any`; nothing is pushed, and the local tag stays |
| A second release that day, such as the repaired one after an undo | `fatal: tag 'release-20261225' already exists`; nothing is pushed |
| `stable` refuses the push | the tag lands anyway and names a release that never happened |
| `$new` is a commit that is not on `main` | it is released, exit 0 |

The read step also fails before the first release, because `origin/stable` does not exist yet. For tonight, read `git log 6b857cf..<commit>` instead.

*Fix*: tested in bash and zsh against a local bare repo.

```bash
new=<commit>; tag=release-$(date +%Y%m%d-%H%M)
git merge-base --is-ancestor "$new" origin/main && git tag "$tag" "$new" && git push --atomic origin "$tag" "${new}:refs/heads/stable"
```

The undo command works as written, including from a clone whose `origin/stable` is out of date. It refuses when `stable` has moved on, which is right. From a clone that never fetched the bad commit, a short hash fails: `cannot parse expected object name`. Put `git fetch origin --tags` before it. That also lists the release tags, and the bad release still has one: delete it, or the next reader may take it for a good one.

**W2. `setup_machine.sh` says it is done, and exits 0, while an old install still wins in a repo.** The old install never updates, so that repo stays behind without a word. Four ways lead there:

- *A local-scope install.* The loop reads `project` only. The README says the script "removes installs made inside single repos".
- *The repo is on a branch with no `.claude/settings.json`.* The script says the repo "is gone". It is not. When the file comes back, so does the old release.
- *Windows.* A `jq` that ends lines with a carriage return makes every path wrong. Every project install is left, each one called "gone".
- *The uninstall fails.* One line on stderr, then the closing message and exit 0.

`Evidence:` a local install at the old commit beside the new user install → exit 0, and the next session loaded the old commit's house style. The same for the missing settings file. A `jq` that adds the carriage return → `left the record of .../cr^M, which is gone`, exit 0.
UNVERIFIED: Windows itself. I added the carriage return to `jq` on Linux.

*Fix*: tested on the real CLI. Five installs of all these kinds became one; every settings file stayed byte for byte; a failed uninstall exits 1.

```bash
jq -r '.plugins["sop@tacsop"][] | select(.scope == "project" or .scope == "local") | "\(.scope) \(.projectPath)"' "$installed" |
    tr -d '\r' | sort -u | {
    left=0
    while read -r scope repo; do
        [ -d "$repo" ] || { echo "left the record of $repo, which is gone"; continue; }
        own=$repo/.claude/settings.json
        [ "$scope" = project ] || own=$repo/.claude/settings.local.json
        copy=$(mktemp)
        [ ! -f "$own" ] || cp "$own" "$copy"
        (cd "$repo" && claude plugin uninstall sop@tacsop --scope "$scope" < /dev/null) || { echo "not removed: $repo" >&2; left=1; }
        [ ! -s "$copy" ] || cat "$copy" > "$own"
        rm "$copy"
    done
    [ "$left" = 0 ]
} || { echo "an old install is left, and it wins in its repo" >&2; exit 1; }
```

**W3. The script stops at its first command where someone once added the marketplace by hand.** `claude plugin marketplace add` writes to the user's settings by default. An entry there with no branch makes the CLI refuse the one with `#stable`. Nothing is changed and the exit is 1, but the message does not say what to do.
`Evidence:` `claude plugin marketplace add <hub>`, then the script → `Cannot add marketplace "tacsop": its source doesn't match its extraKnownMarketplaces entry in user or managed settings`.
*Fix*: before the `add`. Tested: the same machine then ends with one install on `stable`.

```bash
if [ -s "$settings" ]; then
    edited=$(jq 'if .extraKnownMarketplaces.tacsop.source then .extraKnownMarketplaces.tacsop.source.ref = "stable" else . end' "$settings")
    printf '%s\n' "$edited" > "$settings"
fi
```

**W4. The `marketplace` check reads text, not the entry.** It fires on any string that ends in `/tacsop"`, and misses the entry when the address ends in `.git`.

| `.claude/settings.json` holds | Now | Should |
|---|---|---|
| `"additionalDirectories": ["~/projects/github/tacsop"]` | fires | silent |
| marketplace `other`, repo `someone/tacsop` | fires | silent |
| marketplace `tacsop`, address ending in `tacsop.git` | silent | fires |
| the plugin's own `Read(...)` rule | silent | silent |

The `install` check beside it misses local-scope installs. It also misses every install on Windows, where the record uses `\` and git prints `/`.
*Fix*: tested on each row, and on a record with backslashes.

```bash
    "$(jq -c '.extraKnownMarketplaces.tacsop.source // empty' .claude/settings.json 2>/dev/null)"
# and in install:
select(.scope != "user" and (.projectPath // "" | gsub("\\\\"; "/")) == $here)
```

**W5. The ask rules reach further than the README says, and there are four, not three.** It is right for this script to add them: the user approved it, and the README says so in the same paragraph as the install. Three things are missing there.

- *The count.* The approval was for three rules. The script writes four. The fourth, `Bash(git -C * clean*)`, also stops `git -C <folder> commit -m 'a clean commit'`, because `*` matches any text.
- *The reach.* They go into the user's own settings, so they apply in every repo, over that repo's `allow` and over bypass mode. An unattended `claude -p` run cannot ask, so it is refused.
- *How to remove them.* See W6.

`Evidence:` a repo that allows `Bash`, `claude -p` → with the script's settings, that commit and `git clean -n` are denied, and `git clean -n` in bypass mode too. With no user settings, both ran.
*Fix*: tell the user about the fourth rule before the release. In the hub's list, write it as `Bash(git -C * clean)` and `Bash(git -C * clean -*)`; tested: both forms of the clean are stopped and the commit runs. Add to the README: "These rules go into your own `~/.claude/settings.json` and hold in every repo. A `claude -p` run is refused these commands."

**W6. The undo line leaves most of the change behind.** The script's header gives `claude plugin uninstall sop@tacsop --scope user`. That leaves the four ask rules and the marketplace entry with its automatic update. The README gives no undo.
`Evidence:` that command after the script → `settings.json` still holds `permissions.ask` with four rules and `extraKnownMarketplaces.tacsop`.
*Fix*: in the header and the README: "To undo: `claude plugin uninstall sop@tacsop --scope user`, then `claude plugin marketplace remove tacsop`, then delete the ask rules you do not want from `~/.claude/settings.json`."

**W7. Three living documents still tell the old story, and one now cannot be measured.**

- `docs/gaps.md`, G25: its collector compares two lists of repos. This commit changed the second command, which no longer prints a repo. Its question, "whether the install moves to user scope", is settled.
- `docs/tasks.md`: "Bring the other machines over" sends the reader to "both install commands in that repo's `CLAUDE.md`", which the seed no longer has. The four rulings still list `stable` as open.
- `CHANGELOG.md` has no entry. Step 2 of the protocol, in this same commit, asks for one. Every machine must now run a script, so mark it BREAKING.

No shipped file tells the old story: `--scope project` is left only where it removes an install.
*Fix*: one `[doc]` commit before the release.

**W8. Eleven of 23 planted faults pass the tests.** I planted each one alone in a scratch clone. (A 24th, leaving the uninstall's input open, changed nothing with the real CLI, so I left it out.)

| Planted fault | Result |
|---|---|
| The script goes on after a failed `claude` command | **passes** |
| A failed uninstall says nothing | **passes** |
| No check that `claude` and `jq` are there | **passes** |
| Copies of settings files stay in the temp folder | **passes** |
| The closing list prints nothing | **passes** |
| `marketplace` fires on the word `tacsop` anywhere | **passes** |
| `marketplace` ignores an entry that names `stable` | **passes** |
| The `install` advice removes the machine's install instead | **passes** |
| The release pushes `main`, not the named commit | **passes** |
| The undo forces with no lease | **passes** |
| The README updates at project scope | **passes** |
| Twelve others: no `#stable`, no `disable`, no `autoUpdate`, own ask rules lost, no parse check, a link replaced, a repo's file not put back, and five more | caught |

*Fix*: four tests. Run the release and undo blocks from the protocol against a bare repo, as `test_topic_branch_audit.py` does for its block; make the stand-in `claude` fail at each step in turn; give `test_owed.py` the four rows of W4; and give the script a local-scope install.

**W9. The commit's numbers carry no evidence line.** They hold where I could check them. The rig's log has the entry's three sessions with no change, and the other three at 282, 337, and 406 s. It does not hold the 640 s. "Machines follow it down the same way" holds too: 3 of 3 by now, at 114, 271, and 564 s.
*Fix*: put both results in the merge commit with an `Evidence:` line. "Within about ten minutes" is then a measured range, 114 to 564 s over six sessions.

---

## Suggestion

- **S1. Keep a copy of the user's settings.** I found one way to lose content: a disk that fills during the write leaves the file cut short, and the script holds no copy. Add `cp "$settings" "$settings.before-sop"` before the first write. It also makes the undo in W6 simple. `Evidence:` the same write on a full 16 KB disk → `No space left on device`, the old content gone.
- **S2. Say so when `disable` fails.** The plugin is then on in every folder, and only the CLI's own error shows. Add `|| { echo "sop is on in every folder now; run: claude plugin disable sop@tacsop --scope user" >&2; exit 1; }`.
- **S3. A person who turned the plugin on everywhere on purpose finds it off.** `true` becomes `false` with no word about it, on each run. One sentence in the README is enough.
- **S4. "Nothing in a repo names the source or the branch" says more than is so.** No repo names the branch. The seed's `README.md` and `CLAUDE.md` both link to the hub. All 15 repos moved so far still have the entry, until their one commit each. Write: "A repo's settings name neither the source nor the branch."
- **S5. `migrate_to_plugin.py` says "sop plugin on" when it only removes the entry.** It also refuses `"extraKnownMarketplaces": null` as a file that "does not parse". Print `remove the tacsop marketplace entry`, and use `settings.get(...) or {}`.
- **S6. The `install` check cannot see the installs that exist today.** Where an old install wins, the session runs that install's own `owed.sh`, which has no such check. So `setup_machine.sh` is the only alarm for them, which is why W2 matters. Inferred from which commit those sessions loaded.
- **S7. Small ones.** The project trees in `CLAUDE.md` and `README.md` do not list `setup_machine.sh`. "Start a New Repo" clones the hub again, which fails for a reader who has just done "Set Up a Machine" in the same folder; the next line works all the same.

---

## Not Checked

- UNVERIFIED: macOS and Windows themselves. bash 3.2.57 and zsh 5.9 ran on Linux with GNU tools. By reading, the script uses nothing that BSD tools lack.
- UNVERIFIED: the push to GitHub. The release commands ran against a local bare repo.
- A person who presses Ctrl-C while a repo's uninstall runs. By reading: the file loses its "on" line and its layout, no other content, and the copy stays in the temp folder with no name printed.
