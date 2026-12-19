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
  two projects move that pin together);
- every clone of this repository and every curl of its files names one release tag (vYYYY.MM.DD), with `curl -f`,
  and that tag is the newest one when the checkout has tags.

  tools/ci/check-versions.py [ROOT]          exit 1 on a mismatch, with the line
"""
import os
import re
import subprocess
import sys

root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
problems = []


def text(path):
    return open(os.path.join(root, path), encoding='utf-8').read()


def bad(path, no, line, why):
    problems.append(f'{path}:{no}: {why}\n    {line.strip()[:200]}')


# The release the pages hand out: every `git clone` of this repository names it with --branch, every fetch of a file
# from raw.githubusercontent.com names it as the ref and uses `curl -f`, all of them name one tag, and it is the newest
# release tag when the checkout has tags (CI fetches them first). CHANGELOG.md and reports/ keep history: not checked.
TAG_RE = re.compile(r'^v\d{4}\.\d{2}\.\d{2}(?:\.\d+)?$')


def release_tag(repo):
    files = subprocess.run(['git', '-C', root, 'ls-files', '*.md', '*.yml', '*.html'], capture_output=True, text=True,
                           check=True).stdout.split()
    clone = re.compile(r'git clone\b([^\n]*?)https://github\.com/' + re.escape(repo) + r'(?:\.git)?(?![\w.-])')
    raw = re.compile(r'raw\.githubusercontent\.com/' + re.escape(repo) + r'/([^/\s]+)/')
    named = {}
    for path in files:
        if path == 'CHANGELOG.md' or path.startswith('reports/'):
            continue
        for no, line in enumerate(text(path).split('\n'), 1):
            for m in clone.finditer(line):
                b = re.search(r'--branch[ =](\S+)', m.group(1))
                if not b:
                    bad(path, no, line, 'clones main: give the release with --branch <tag>')
                else:
                    named.setdefault(b.group(1), []).append(f'{path}:{no}')
            for m in raw.finditer(line):
                named.setdefault(m.group(1), []).append(f'{path}:{no}')
                if 'curl' in line and not re.search(r'curl\s+-[a-zA-Z]*f', line):
                    bad(path, no, line, 'curl without -f saves an error page as the file')
    for ref, where in sorted(named.items()):
        if not TAG_RE.match(ref):
            problems.append(f'{", ".join(where)}: {ref} is not a release tag (vYYYY.MM.DD)')
    if len(named) > 1:
        problems.append('the pages name more than one release: ' +
                        '; '.join(f'{r} ({", ".join(w)})' for r, w in sorted(named.items())))
    tags = subprocess.run(['git', '-C', root, 'tag', '-l', 'v2*'], capture_output=True, text=True).stdout.split()
    tags = sorted((t for t in tags if TAG_RE.match(t)), key=lambda t: [int(x) for x in t[1:].split('.')])
    mine = sorted(named)[0] if len(named) == 1 else None
    # a release commit names its tag before the tag exists (the tag goes on the merged commit): allowed on pull requests
    # and pushes (RELEASE_PENDING=1, set by check.yml) when it sorts after every tag; the daily run needs the tag
    ahead = bool(tags and mine and TAG_RE.match(mine) and mine not in tags and
                 [int(x) for x in mine[1:].split('.')] > [int(x) for x in tags[-1][1:].split('.')])
    if ahead and os.environ.get('RELEASE_PENDING') == '1':
        print(f'release: {mine} is not tagged yet: once merged, git tag -a {mine} on the merged commit and push the tag')
    elif tags and mine and mine != tags[-1]:
        problems.append(f'the pages name {mine}, the newest release tag is {tags[-1]}' +
                        ('' if mine in tags else f' ({mine} does not exist)'))
    print(f'release: the pages name {", ".join(sorted(named)) or "none"}; newest tag here: '
          f'{tags[-1] if tags else "none (no tags in this checkout: only checked that the pages agree)"}')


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

release_tag('Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus')

for p in problems:
    print('MISMATCH', p)
print(f'{len(problems)} mismatches')
sys.exit(1 if problems else 0)
