"""The branch audit in the using-topic-branches skill, run as written.

Its table calls a branch with nothing unique "Safe to delete". A release pointer such as `stable`
always looks like that, and machines update from it.
"""

import subprocess

from tests.shipped import ROOT

SKILL = ROOT / ".claude" / "skills" / "using-topic-branches" / "SKILL.md"


def test_the_audit_lists_a_merged_topic_branch_and_never_the_release_pointer(tmp_path):
    audit = SKILL.read_text(encoding="utf-8").partition("## Auditing Standing Branches")[2].split("```bash\n")[1].split("```")[0]
    setup = """
    export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid
    git init -q --bare hub.git && git init -q -b main work && cd work && git remote add origin ../hub.git
    git commit -q --allow-empty -m x && git branch topic/done && git branch stable && git push -q origin main stable topic/done
    """
    result = subprocess.run(["bash", "-ec", setup + audit], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert [line.split()[0] for line in result.stdout.splitlines()] == ["topic/done", "origin/topic/done"]
