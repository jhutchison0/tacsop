# Review: ARMORY Wave 2 Gate (task 2d)

**Author**: code-reviewer
**Date**: 2026-12-22
**Type**: Code review

**Verdict: GO-WITH-FIXES.** 1 Critical, 6 Warning, 8 Suggestion. Fix C1, W1, W2, and W3 before `main` is pushed.

**Reviewed**: `main..03b8892` on `topic/armory-plugin`, in clones. `014feda` landed on the branch during the review; I checked it for private terms and nothing else.

The plugin itself works. Installed by hand, it loads ten skills, six commands, four agents, and three hook events, and all three hooks fire from the installed copy. The seeded repo never gets that far: nothing it prints or contains says to install the plugin, and nothing says it is missing.

**How it was tested.** Claude Code 2.1.355 with its own empty `CLAUDE_CONFIG_DIR`, no login, and no model. A git `insteadOf` rule pointed the seeded repo's real `github` source at a local clone. To see what a session sends and what each tool does, I ran `claude -p` against a local stub that logs requests and replays scripted tool calls. So "the model is sent X" below is observed, and "the model does X" is not.

---

## Critical

### C1. A repo seeded by the script never gets the plugin, and nothing says so

**Where**: `scripts/new_repo.py`, `_next_steps`; `scripts/seed/CLAUDE.md`, House Style; `scripts/seed/README.md`, Setup.

**What**: `enabledPlugins` in a project turns a plugin on. It does not install it. The docs: "a plugin enabled only in your project's `.claude/settings.json` doesn't load at session start until you install it on your machine" ([plugin loading](https://code.claude.com/docs/en/plugins/loading.md#enabled-in-project-settings-but-not-installed)). Neither the printed steps nor the seed names an install command. The two commands they do name, for updating, both fail.

**Why it matters**: the user follows every step and gets a green suite. The repo has no commands, no agents, no house style, and no audit hook, while its `CLAUDE.md` says "The `sop` plugin supplies the house style at session start". The same holds for each new clone and each new machine. The pilot's 30 days would measure an absent plugin. A rehearsal from a local-path marketplace would not show this, because the docs say those plugins load with no install.

**Fix**: add two commands, once per clone, to all three places. In `_next_steps`, put them after the commit:

```bash
claude plugin marketplace add jhutchison0/tacsop --scope project
claude plugin install sop@tacsop --scope project
```

Pin both lines in `test_success_prints_what_to_run_next`, and test that the seed's `CLAUDE.md` and `README.md` hold them. Reword the House Style sentence: "Once installed, the `sop` plugin supplies". Run 2e from the printed steps, not from memory.

Evidence, in a fresh seeded repo:

```
session after the printed steps   lines naming sop: 0; no plugin error
claude plugin marketplace update  ✘ Marketplace 'tacsop' not found
claude plugin update sop@tacsop   ✘ Plugin "sop" not found
claude plugin install, alone      ✘ No marketplace by that name has been added
marketplace add, then install     ✔ installed (scope: project); git status prints nothing
session after both                20 sop: names (10 skills, 6 commands, 4 agents); SessionStart hook fired
```

UNVERIFIED: an interactive session. By the docs, accepting the trust dialog registers the marketplace, so there `install` alone may do, and the `/plugin` Errors tab names the missing install.

---

## Warnings

### W1. In a plugin repo, a skill's sidecar files need a permission grant

**Where**: `scripts/new_repo.py`, `_settings`; every shipped "see the X skill's `Y.md`".

**What**: 2a replaced paths with "invoke the writing-simple-and-direct skill and review per its `REVIEWING.md`". The skill opens. Its `REVIEWING.md` sits in the plugin cache, outside the project, so `Read` asks first. In a `-p` run the read is refused. In the hub the same read needs nothing.

**Why it matters**: this is the plan review's C3 again, one step later. `code-reviewer` can open the skill and not the protocol. The ten skills ship 26 such files, `VERTICAL-SLICING.md` and `ISOLATION.md` among them.

**Fix**: seed one allow rule, and pin it in `test_the_settings_take_the_plugin_and_the_hub_ask_rules_only`:

```json
"allow": ["Read(~/.claude/plugins/cache/tacsop/**)"]
```

In 2e, have `sop:code-reviewer` quote a severity rule from the prose `REVIEWING.md`, as C3's fix asked.

Evidence: scripted calls in the installed repo, folder trusted, default mode.

```
                                  as seeded   with the rule   hub (control)
main   Skill writing-simple-...   ok          ok              ok
main   Read  REVIEWING.md         refused     ok              ok
agent  Read  REVIEWING.md         refused     ok              ok
```

The refusal reads "Claude requested permissions to read from ... but you haven't granted it yet". `acceptEdits` gives the same result.
UNVERIFIED: auto mode, where a classifier decides; that needs a model.

### W2. The model is not told that five of the six commands exist

**Where**: `.claude/commands/{pcc,pci,task,sitrep,session-start}.md`; `.claude/commands/session-end.md`, Step 2.

**What**: those five files have no frontmatter. In the hub the model's skill list shows them. From a plugin, the list omits them. 2a also removed the path from Step 2, which now says "The authoritative check list is the `/pcc` command itself". In a plugin repo, `Skill pcc` fails with no hint, and only `sop:pcc` works.

**Why it matters**: the plan keeps `/pcc` callable by the model because Step 2 needs it. The seed's `CLAUDE.md` lists the prefixed names, which helps. A stranger who installs the plugin has no such line, so Step 2 names a check the model cannot find, and may be reported as done from memory.

**Fix**: give each of the five a `description:`, with `pcc.md` and `pci.md` in a `[gate]` commit. Then change `test_listed_command_frontmatter_is_valid_where_present` to require one. Its docstring says "the description defaults to its first line", which does not hold for the model's list.

Evidence:

```
                         as shipped                 with a description
sop:pcc in model's list  no                         yes
Skill pcc                Unknown skill: pcc         Unknown skill: pcc. Did you mean sop:pcc?
Skill sop:pcc            ok                         ok
```

Full suite with all five described → `collected=1051 passed=1051 skipped=0`.

### W3. The plugin can lose its audit hook with every test green

**Where**: `tests/unit/test_plugin_marketplace.py`.

**What**: the tests check that each registered hook exists. They do not check that the audit hook is registered. Six faults went into one clone together: the audit hook deleted, `"source": "./src"`, a pinned `version`, two agents dropped, `/session-end` made model-invocable, and `/session-start`'s package line broken. The full suite passed.

**Why it matters**: each fault is silent for a consumer. `source` empties the plugin. A `version` stops every update until someone changes it, against D3. A dead audit hook looks like a clean log.

**Fix**: pin these in one test each:

- `PostToolUse` has matcher `Write|Edit` and runs `post-tool-shift-left-audit.sh`; the session events have no matcher.
- `source == "./"`, and neither `version` nor a `plugin.json` exists.
- The skill and agent lists equal a written-out set, as the commands already do.
- `session-end.md` carries `disable-model-invocation: true`.
- Step 1.5's `sed` line, run in the seeded repo, prints its package.

Evidence: stacked mutant, full suite → `collected=1035 passed=1035 skipped=0`. Of 28 single mutants, run against the ten test files that could catch them, 11 were killed and 17 survived. The survivors not named above: matcher `Write` or `Bash`; `SessionStart` limited to `resume`; `recording-architecture-decisions` or `maintaining-project-context` unlisted; the seed's update command at user scope; bare `/pcc` in the seed; the seed README without its install line; `OSError` uncaught in `new_repo.py`; a `../../settings.json` path in shipped text.

### W4. Without `jq`, both hooks do nothing, and no one is told `jq` is needed

**Where**: `scripts/seed/CLAUDE.md` and `README.md`, Setup; `_next_steps`; `.claude/hooks/session-start-kernels.sh`.

**What**: both hooks exit 0 in silence when `jq` is missing. The long template guide names `jq` on eight lines. The seed never does.

**Fix**: name `jq` in the seed's Setup. Better, have the kernel hook speak, since fixed JSON needs no `jq`:

```bash
command -v jq >/dev/null 2>&1 || {
  echo '{"systemMessage":"sop plugin: jq is not installed, so the house style and the test audit are off."}'; exit 0; }
```

Evidence: each hook, run from the installed copy on sample input with a `PATH` that lacks `jq` → no output, `rc=0`.

### W5. Two shipped agents receive kernels that name skills they cannot open

**Where**: `tools:` in `.claude/agents/proposer.md` and `test-runner.md`; `test_agent_that_names_a_skill_may_open_it`.

**What**: the `SubagentStart` hook sends all four agents "All prose artifacts follow the writing-simple-and-direct skill" and three lines like it. `proposer` writes proposals and `test-runner` reports results. Neither lists `Skill`. The test reads the agent's own text, so it cannot see what the hook adds.

**Fix**: add `Skill` to both, and have the test require it of every shipped agent.

Evidence: `grep '^tools:' .claude/agents/{proposer,test-runner}.md` → no `Skill` in either; the hook fires for `sop:code-reviewer`, with no matcher to exclude the others.

### W6. `python-prototyper` describes the hub's folders to every consumer

**Where**: `.claude/agents/python-prototyper.md`, lines 15 and 18.

**What**: the "Project Layout" lists `decision_science/` ("MAUT scorer, value functions") and `scripts/` ("Doctrine propagation and adoption, lake preflight"). Neither is true in a seeded repo. 2a's purpose is shared text that is true in both channels; its test bans path strings and cannot see this.

**Fix**: delete line 15. Change line 18 to "`scripts/`: Command-line entry points, where the repo has them". Add `decision_science` to the banned list.

---

## Suggestions

**S1. Refuse names that shadow the seed's own dependencies.** `yaml`, `pytest`, `dotenv`, `hypothesis`, and `setuptools` are all accepted. A repo named `yaml` starts with 6 failing tests. Add them to the `("tests", "src")` tuple.

**S2. Copy only tracked seed files.** `SEED.rglob("*")` takes whatever is in the folder. A stray `scripts/seed/.env` was copied into the new repo while `git status` in the hub showed nothing. List the seed files by name, as `COPIED` does.

**S3. Say what a failed write leaves.** When a write fails part-way, the folder keeps what was written, the message does not say so, and a second run refuses the folder. Write to a sibling folder and rename it, or name the leftovers in the error.

**S4. Refuse a destination inside the hub.** `python scripts/new_repo.py my-tool`, run from the hub's root, writes a repo inside the hub.

**S5. Point the seed's `CLAUDE.md` at its own documents.** It never names `docs/design/pillars.md`, `docs/tasks.md`, or `docs/gaps.md`, and it does not say that tests come first. The last code block has no lead-in; say it updates the plugin.

**S6. Restore the source in `docs/plans/OPORD-FORMAT.md`.** "Start from the usual escalation paths" replaced a pointer to the roster, which lists six. The reader now has four and cannot tell that any are missing. Rewrite: "Start from the escalation paths in the repo's agent roster; without one, use these:". No other reworded passage lost its use in the hub.

**S7. Tell a plugin repo to skip the pasted kernels.** `ADOPTION.md` in both style skills says to paste the kernel into `CLAUDE.md`. In a plugin repo that sends it twice, and would spoil MOE 4's comparison. Add: "A repo on the `sop` plugin skips steps 1 and 3."

**S8. Two stale names in neighbouring channels.** A repo made by the README block keeps `CLAUDE.md` lines for `new_repo.py` and `.claude-plugin/`, which the block deletes. `/pcc` check 1 lists a staged `.env.example` as a failure; that rule predates this branch.

---

## Checked and Sound

| Question | Result |
|---|---|
| `claude plugin validate .` | Passes, also with `--strict`. It lists every component as not read, as W12 of the plan review said |
| Settings keys | `extraKnownMarketplaces`, `enabledPlugins`, and `permissions.ask` match the settings reference |
| Marketplace fields | Inline `hooks`, `strict: false`, explicit lists, and no `plugin.json`: the entry is the manifest, as documented |
| Agent frontmatter | `tools`, `model`, and `memory` are supported in plugin agents. Memory goes to `.claude/agent-memory/sop-code-reviewer/`, which the seed ignores |
| Unprefixed skill names | `Skill writing-simple-and-direct` opens the plugin's copy, in the main session and in `sop:code-reviewer` |
| `SubagentStart` | Fires for `sop:code-reviewer`; the kernels are in its request |
| `disable-model-invocation` | Holds for `sop:session-end`: the Skill tool refuses it, and typing it works |
| Audit hook | Writing an untested file in the seeded repo logged `MISSING_TEST` |
| Resumed session | One copy of the kernels, not two |
| Seeded repo | Its steps run as printed: `95 passed, 2 skipped`. `/pcc` check 5 prints nothing. Step 1.5 prints the machine line |
| `new_repo.py` | Leaves a full folder, a symlink to one, a file in its place, and a read-only parent untouched, with a clear message |
| Copy channels | `adopt_doctrine.py` exits 0 on `main` and on the branch, and copies no plugin file. The README block's tests pass |
| D7 | No line in the range tells an existing consumer to adopt the plugin |
| Private terms | 0 hits in the tree, the added lines, the 13 unpushed commits and their messages, `014feda`, and the seeded files. This machine's list holds 2 terms, so a clean result covers only those |

Suite on a clean clone of `03b8892` (tested).
Evidence: the parallel suite script → `collected=1051 passed=1051 skipped=0 CI=unset`, exit 0.

**Claims in the commit messages.** None carries an `Evidence:` line. I re-ran those the change rests on, and they hold:

- `7d86f85`, "35 failed and 178 passed" on the old text → `35 failed, 178 passed`.
- `d5334a4`, red before the mode fix → `3 failed, 58 passed`, `test_git_records_every_hook_as_executable` among them.
- `b07beb2`, "writes 35 files" → `--list | wc -l` prints `35`.

`b07beb2` also says the settings "enable the plugin". That is true of the key and not of the result; see C1.

## Before the Merge

1. Apply C1 and W1 to W6.
2. Seed a repo, run only what it prints, and start a session. The list must show `sop:` names.
3. Repeat W1's three reads and W2's three calls.
4. Delete the audit hook from the marketplace file and watch a test fail.
