#!/usr/bin/env python3
"""The versions a reader acts on agree with the procedure. docs/procedure.md is the source: the driver version in its
step 3 heading and the commits its `git clone` + `git checkout` blocks pin (the fork, geforce-bar1-resize). Then:

- README.md, SETUP-WITH-AI.md and tools/which-setup.py name no other version of that driver branch (aikitoria's
  620.85.02 only on a line that names aikitoria), and every `apt install ... nvidia-driver-N-open` command of the
  procedure installs that branch;
- which-setup.py's install line installs that branch and names that version;
- docs/index.html's "620, which the procedure installs now" lines and its first card name that branch;
- the short pin of step 4, docs/results/README.md's current pin and docs/security-review.md's reviewed commits are the
  fork commit step 7 checks out;
- which-setup.py and docs/procedure.md name the same release of VRAMShare's NCCL fork;
- with VRAMSHARE=DIR (a checkout of VRAMShare): its machine-setup.md pins the same geforce-bar1-resize commit (the
  two projects move that pin together).

  tools/ci/check-versions.py [ROOT]          exit 1 on a mismatch, with the line
"""
import os
import re
import sys

root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
problems = []


def text(path):
    return open(os.path.join(root, path), encoding='utf-8').read()


def bad(path, no, line, why):
    problems.append(f'{path}:{no}: {why}\n    {line.strip()[:200]}')


proc = text('docs/procedure.md')
m = re.search(r'^## 3\. NVIDIA driver (\d+)\.(\d+)\.(\d+) ', proc, re.M)
if not m:
    sys.exit('docs/procedure.md: no "## 3. NVIDIA driver X.Y.Z" heading to read the driver version from')
DRIVER, BRANCH = '.'.join(m.groups()), m.group(1)
CLONE = re.compile(r'^[ \t]*git clone https://github\.com/[\w.-]+/([\w.-]+?)(?:\.git)?(?:[ \t][^\n]*)?\n'
                   r'[ \t]*(?:cd [^\n]*\n[ \t]*)?git checkout ([0-9a-f]{40})$', re.M)


def pins(t):
    return dict(CLONE.findall(t))


PINS = pins(proc)
if 'geforce-dynbar1-p2p' not in PINS:
    sys.exit('docs/procedure.md: no "git clone .../geforce-dynbar1-p2p" + "git checkout <commit>" block')
PIN = PINS['geforce-dynbar1-p2p']
print(f'procedure: driver {DRIVER}, pins ' + ', '.join(f'{r} {c[:7]}' for r, c in PINS.items()))

same_branch = re.compile(rf'\b{BRANCH}\.\d+\.\d+\b')
for path in ('README.md', 'SETUP-WITH-AI.md', 'tools/which-setup.py'):
    for no, line in enumerate(text(path).split('\n'), 1):
        for v in same_branch.findall(line):
            if v != DRIVER and 'aikitoria' not in line.lower():
                bad(path, no, line, f'driver {v}, the procedure installs {DRIVER}')

installs_proc = 0
for no, line in enumerate(proc.split('\n'), 1):
    for b in re.findall(r'apt(?:-get)? install\b.*?\bnvidia-driver-(\d+)-open', line):
        installs_proc += 1
        if b != BRANCH:
            bad('docs/procedure.md', no, line, f'installs nvidia-driver-{b}-open, step 3 is driver {DRIVER}')
if not installs_proc:
    problems.append('docs/procedure.md: no "apt install ... nvidia-driver-N-open" command found')

ws = text('tools/which-setup.py')
installs = re.findall(r"apt install -y nvidia-driver-(\d+)-open\s+# (\d+\.\d+\.\d+)", ws)
if not installs:
    problems.append('tools/which-setup.py: no "apt install -y nvidia-driver-N-open   # X.Y.Z" line found')
for branch, version in installs:
    if (branch, version) != (BRANCH, DRIVER):
        problems.append(f'tools/which-setup.py: installs nvidia-driver-{branch}-open ({version}), the procedure '
                        f'{BRANCH} ({DRIVER})')

html = text('docs/index.html')
now = re.findall(r'with (\d{3}), which (?:it|the procedure) installs now', html)
if not now:
    problems.append('docs/index.html: no "with N, which ... installs now" line found')
for no, line in enumerate(html.split('\n'), 1):
    for b in re.findall(r'with (\d{3}), which (?:it|the procedure) installs now', line):
        if b != BRANCH:
            bad('docs/index.html', no, line, f'says the procedure installs {b}, it installs {BRANCH}')
    for b in re.findall(r"NVIDIA\\'s driver (\d{3}), then a patched build", line):
        if b != BRANCH:
            bad('docs/index.html', no, line, f'the patched build on {b}, the procedure uses {BRANCH}')

m = re.search(r'pinned to `([0-9a-f]{7,})`', proc)
if not m or not PIN.startswith(m.group(1)):
    problems.append(f'docs/procedure.md: step 4 says "pinned to `{m.group(1) if m else "?"}`", step 7 checks out '
                    f'{PIN[:7]}')
res = text('docs/results/README.md')
m = re.search(r'\*\*`([0-9a-f]{7,})`\*\*, the pin since', res)
if not m or not PIN.startswith(m.group(1)):
    problems.append(f'docs/results/README.md: the current pin is `{m.group(1) if m else "?"}`, step 7 checks out '
                    f'{PIN[:7]}')
if PIN not in text('docs/security-review.md'):
    problems.append(f'docs/security-review.md: the commit step 7 checks out, {PIN}, is not among the reviewed ones')

rel = {path: set(re.findall(r'v\d+\.\d+\.\d+-vramshare\.\d+', text(path)))
       for path in ('tools/which-setup.py', 'docs/procedure.md')}
if len(set().union(*rel.values())) > 1:
    problems.append('the NCCL fork release differs: ' + '; '.join(f'{p} {sorted(v)}' for p, v in rel.items()))

other = os.environ.get('VRAMSHARE')
if other:
    theirs = pins(open(os.path.join(other, 'docs', 'machine-setup.md'), encoding='utf-8').read())
    mine = PINS.get('geforce-bar1-resize')
    if theirs.get('geforce-bar1-resize') != mine:
        problems.append(f'geforce-bar1-resize: the procedure pins {mine}, VRAMShare\'s machine-setup.md '
                        f'{theirs.get("geforce-bar1-resize")}: the two projects move that pin together')

for p in problems:
    print('MISMATCH', p)
print(f'{len(problems)} mismatches')
sys.exit(1 if problems else 0)
