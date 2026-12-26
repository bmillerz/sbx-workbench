"""Run: python3 -I tests/test_no_claude_trailer.py — feeds the hook the JSON Claude Code would (needs jq)."""
import json
import os
import subprocess

here = os.path.dirname(os.path.abspath(__file__))
hook = os.path.join(here, '..', 'kits', 'claude-config', 'files', 'no-claude-trailer')
T = 'Co-Authored-By: Claude <noreply@anthropic.com>'


def code(command):
    r = subprocess.run([hook], input=json.dumps({'tool_name': 'Bash', 'tool_input': {'command': command}}),
                       capture_output=True, text=True)
    assert (r.returncode == 2) == bool(r.stderr), r
    return r.returncode


for blocked in (
    f'git commit -m "fix: x\n\n{T}"',
    'git add -A && git commit -qm "x\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" && git log -1',
    f'git -C /repo commit -m "x" -m "{T}"',
    f'git checkout main && git merge --no-ff f -m "Merge: x\n\n{T}"',
    f"git commit -F - <<'EOF'\nx\n\n{T}\nEOF",
):
    assert code(blocked) == 2, blocked

for allowed in (
    'git commit -m "fix: x"',
    'git commit -m "x\n\nCo-Authored-By: Jane <jane@example.com>"',
    f'git log --grep "{T}"',
    f'grep -r "{T}" .',
    'ls',
):
    assert code(allowed) == 0, allowed

print('ok')
