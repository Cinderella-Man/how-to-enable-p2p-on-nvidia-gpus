<a id="security-review-of-the-fork"></a>
# Is the patched driver safe to load? The security review

- **What you get:** the answer to "am I about to run a stranger's kernel patch as root?". Everything in the patched
  driver that is not NVIDIA's own code was read, and no malicious code was found. Six things about it are risky all
  the same, and each is listed with what to do about it.
- **Who it is for:** you, before [procedure.md step 8](procedure.md#8-get-the-patched-driver-source) downloads the
  patched driver's source.
- **How to use it:** read the verdict and the six risks. The sections after them are the evidence: exactly which
  code was reviewed, when, what each of the fork's own commits changes, and how to repeat the review on a newer
  version.

## Verdict: no malicious code found

Before loading a third-party kernel driver as root, it is worth knowing what is in it. The patched driver is NVIDIA's
official [open kernel modules](glossary.md#closed-driver-open-kernel-modules), version 620.73.04, plus the changes of
[Cinderella-Man/geforce-dynbar1-p2p](https://github.com/Cinderella-Man/geforce-dynbar1-p2p), the fork this guide
uses. The review covers those changes and nothing else, up to the commit
[procedure.md](procedure.md#8-get-the-patched-driver-source) pins
([the scope, below](#scope-only-what-is-not-nvidias-code)). The changes were first reviewed on 615.71.09, the
version this guide used until December 2026; [the 620.73.04 version](#the-62073-04-version) was compared with that
review file by file.

In plain words: the driver part does not talk to the network, does not read or write files, starts no programs and
gives nobody more rights. The scripts do not talk to the network either, and they write only to the paths they
document. There are no binary files among the changes.

The whole diff was read hunk by hunk (kernel driver, contrib scripts,
[integrity test](glossary.md#integrity-test), packaging, tests), and grepped for red flags:

- **Kernel driver:** no network or file I/O from the kernel (`sock_*`, `filp_open`, `kernel_read/write`, `vfs_*`), no
  process spawning (`call_usermodehelper`), no credential or capability changes, no new ioctls, no encoded blobs. The
  changes are dynamic [BAR1](glossary.md#bar1-the-memory-window) windows, forced
  [P2P](glossary.md#p2p-peer-to-peer-peer-access) capabilities, the UVM BAR1 gate, and hugepage pinning: all P2P, BAR1
  or UVM work. Several existing bounds checks on mmap paths were made stricter, not weaker.
- **Scripts:** no network access (a report URL is only printed). Writes go only to the documented paths: `updates/p2p`,
  `/etc/depmod.d/p2p.conf`, `/etc/modprobe.d/zz-*.conf`, `/run/modprobe.d/`, `/var/backups/...`,
  `/var/lib/geforce-dynbar1-p2p`. Every `rm -rf` targets a fixed path or a temp directory.
- **Integrity test** (`contrib/integrity/p2p-integrity.cu`): only CUDA allocation, copies, kernels and compares. No
  file, network or exec I/O. Its report (CPU, board, PCIe paths, no UUIDs) stays local.
- **Build and packaging:** Kbuild/Makefile only add an include path and an optional debug define. DKMS packaging builds
  offline.
- **Hidden tricks:** no zero-width or bidirectional Unicode in the diff. `.github/` holds only issue templates and a
  funding file, no CI workflows.
- **The fork's own eighteen commits** are described one by one
  [below](#the-forks-own-eighteen-commits-one-by-one). None adds network access, new ioctls or privileges. One of
  them, `25c929e`, lets you lift one of NVIDIA's own refusals with a key that is off unless you set it (risk 6).

What was **not** covered: the correctness of the new locking and refcounting (bugs there would mean instability, not
malice), and the external `geforce-bar1-resize` tool, which step 4b uses for every card whose BAR1 is smaller than its
memory; [procedure.md step 4b](procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory) notes what was checked
in it before it ran on the test rig.

## Risky but legitimate: know these

1. **P2P safety checks are bypassed by design.** On GA102 cards (RTX 3080, RTX 3080 Ti, RTX 3090, RTX 3090 Ti) the
   driver forces P2P read/write over BAR1 and skips NVIDIA's chipset and topology checks. On an untested platform
   that can mean silent data corruption or hangs. That is why the integrity test
   ([step 14](procedure.md#14-integrity-test)) is not optional. The fork has put two of those refusals back: for cards
   on two Intel CPU sockets (`acd74cf`) and on two root ports of an Intel desktop or laptop CPU (`e067c4a`).
2. **IOMMU in passthrough mode** ([`iommu=pt`](glossary.md#iommu-passthrough-iommupt)) lets the GPUs read and write
   any part of system RAM directly (DMA). It is standard for P2P setups, but it is a security trade-off for the whole
   machine.
3. **Do not use the top-level `install.sh`.** It runs `sudo make modules_install` over the stock modules with no backup
   and no checksum pinning. Use the `contrib/` flow from [procedure.md](procedure.md), which backs up, pins and can
   fall back.
4. **The scripts run your config as root.** `contrib/config.sh` is sourced, and `DRAIN_CMD`/`RESTORE_CMD` run via
   `sh -c`. Keep the checkout owned by you and not writable by others.
5. **Known low-severity issues upstream documents itself:** a BAR1 range can leak on a lock failure, and memory-safety
   assumptions in the hugepage pin path hold only while `os_lock_user_pages` is the only producer. Neither is
   reachable by unprivileged users.
6. **`RMPeerIoMemBar1=1` lifts one of NVIDIA's own refusals.** NVIDIA's driver will not register a range inside a GPU's
   BAR1 as I/O memory, because "full-duplex P2P over BAR1" can deadlock; on the test rig, heavy reads in both
   directions at once reset the whole machine. Set the key only for the second route in
   [mixed-generations.md](mixed-generations.md), and move data one way at a time.

## Scope: only what is not NVIDIA's code

The scoping below was done on the 615.71.09 version first; [the 620.73.04 version](#the-62073-04-version), the one the
guide pins now, was scoped the same way. The fork's history contains NVIDIA's official
[open-gpu-kernel-modules](https://github.com/NVIDIA/open-gpu-kernel-modules) tag `615.71.09` (commit
`61dcc93722ecb418bb5f2e00923f05b4b8051dd1`, checked against NVIDIA's repository). So everything that is not NVIDIA's
code is exactly this diff:

```bash
git diff 61dcc93722ecb418bb5f2e00923f05b4b8051dd1 13533a2e3beb2bfed640f3552d5072f81fe37319
```

That is 41 commits by noon-at-cgn (10), dingiv (7), aikitoria (4), the fork owner (17), Duanyll (2) and Ubsefor (1). It
touches 133 files, about 6,500 lines without docs: roughly 3,000 in the kernel driver, 2,000 in shell scripts, and the
rest tests and packaging. There are **no binary files** in the diff.

### When it was reviewed

The review was done on 2026-11-23 and extended on 2026-11-24, 2026-11-25, 2026-11-28 and 2026-11-30, each time to a
newer commit of the fork. The table says what was new each time:

| Reviewed | Up to commit | What was new |
|---|---|---|
| 2026-11-23 | `e5ad35de7fe517ffa85ff6d057777be7cb9ff465` | the first review: the whole diff |
| 2026-11-24 | `25c929e8cfebe69f98fd07267aa28cab52b9a6b8` | two more commits: a change to one script and its tests, and an opt-in driver key |
| 2026-11-25 | `b70b69c85093fd68d927add3d54bdadc8167c54f` | two more commits: two script helpers with a test, and a counting change in the driver |
| the same day | `d8f11e2b345d66c1a4c16468188ac142e9e0b017` | two more commits: a P2P capability check put back in the driver, and a script message |
| 2026-11-28 | `9f803069d60e2aae46baac0bfee2e75fd7e19260` | one more commit: the last line and the `topo` lines `p2p-check.sh` prints |
| then | `43611128eda058e474cdc616b9c19d4f0fa5ba51` | three more commits: links, a P2P refusal for Intel client CPUs in the driver, and the scripts' verified cards |
| then | `85929ec7ad9fda064f5d08fbc00172d86c5a4a46` | four more commits, scripts and the integrity test only |
| 2026-11-30 | `13533a2e3beb2bfed640f3552d5072f81fe37319` | two more commits, scripts and their tests only. The commit the guide pinned until 2026-12-11 |
| 2026-12-11 | `cfcccdcdfaaf35382aaf445d849cee5285ba4913` | the same changes on NVIDIA's 620.73.04: [their own section](#the-62073-04-version), below. The commit the guide pinned until 2026-12-18 |
| 2026-12-18 | `35e997e03a2370d24232965a650f8992aa663e60` | three more commits, scripts, their tests and the README only (`git diff cfcccdc 35e997e -- kernel-open src` is empty): `p2p-check.sh`'s ending when every pair is refused, the integrity build's choice of `nvcc` (it runs `nvidia-smi` and `nvcc --version`, reads nothing else), and `p2p-enable.sh`'s gate (reads the build's time, writes nothing new). No network access. This is the commit [procedure.md](procedure.md#8-get-the-patched-driver-source) now pins |

### The fork's own eighteen commits, one by one

Eighteen of the 41 commits are the fork's own, seventeen by the fork owner and the first by Ubsefor: `9504c3e`,
`e5ad35d`, `21f0c27`, `25c929e`, `4c5a97a`, `b70b69c`, `acd74cf`, `d8f11e2`, `9f80306`, `44562b5`, `e067c4a`,
`4361112`, `2d2f6c6`, `1d38c89`, `6a79a2a`, `85929ec`, `2d07df9`, `13533a2`. Why each exists is in
[how-it-works.md](how-it-works.md#what-the-fork-changes-compared-to-upstream). What each touches:

- `9504c3e`, `e5ad35d`, `21f0c27` and `25c929e`, in that order, are a 4-line `#if` change, a 14-line `awk` change, a
  change to `contrib/p2p-check.sh` (9 lines: it counts the pairs the integrity test ran, and a run that tests none is
  a FAIL) with its stand-in tests, and a 33-line driver change in `osmemdesc.c` and `nvrm_registry.h`. That last one
  reads one registry key, `RMPeerIoMemBar1`, on the GPU that registers I/O memory, and only when it is 1 skips one
  existing check (a range inside another GPU's BAR1). It adds no I/O, ioctls or privileges. NVIDIA's check just
  before it, that only root may register I/O memory (unless NVIDIA's own `PeerMappingOverride=1` is set), stays: on
  the test rig a normal user's registration is still refused. Off unless you set it: see
  [risk 6](#risky-but-legitimate-know-these).
- `4c5a97a` and `b70b69c` change two `find` patterns in `contrib/common.sh` (only `nvidia.ko` and its compressed forms
  count as a module) with a stand-in test, and 40 lines in `_nvGpuOpsDynBar1Create` (`nv_gpu_ops.c`): the peer-window
  budget is counted per remote GPU instead of over all of them, and a refused window logs a rate-limited line. No
  I/O, ioctls or privileges, and no check is removed.
- `acd74cf` moves NVIDIA's list of Intel [root ports](glossary.md#root-port-host-bridge-socket) into a helper and
  repeats NVIDIA's own check with it in `p2pGetCapsStatus` (`p2p_caps.c`): two cards on two Intel CPU sockets get no
  P2P, unless NVIDIA's [`ForceP2P`](glossary.md#forcep2p) key is set; plus the same test in `contrib/chips.sh` and a
  stand-in test. It reads one existing registry key and adds a check rather than removing one.
- `d8f11e2` changes what `p2p-check.sh --integrity` prints after a time-out (13 lines; it runs the test binary's
  host-only `--selftest` to count the planned cases), with a stand-in test.
- `9f80306` changes only what `p2p-check.sh` prints (its last line without `--integrity`, and its `topo` lines), with
  its stand-in tests and a README comment.
- `44562b5` changes links.
- `e067c4a` adds 164 lines to `p2p_caps.c`: two helpers that read the CPU's family and model (already read by NVIDIA's
  code at init) and the two GPUs' root port vendor and address, and a refusal of the pair in `p2pGetCapsStatus` when
  both GPUs sit on different root ports of an Intel client CPU, unless NVIDIA's `ForceP2P` is set; it adds a check and
  removes none, with no I/O, ioctls or privileges.
- `4361112` changes the scripts' list of verified cards and their texts, with the tests and docs.
- `2d2f6c6`, `1d38c89` and `6a79a2a` change how `p2p-install.sh` writes and checks its depmod.d file and what
  `p2p-check.sh` checks (read-only: `modinfo`, the depmod.d files).
- `85929ec` changes what the integrity test prints on a mismatch (a counter and a copy of the wrong words in its own
  buffers).
- `2d07df9` names the verified cards in the scripts' output by the PCI device id they already read, and adds one
  read-only `dpkg-query -W` call to `p2p-install.sh`, which prints a warning when installed 615 packages are not held,
  with a stand-in test.
- `13533a2` adds two `shellcheck` comments.

No network access, no new writes outside the files they already manage.

<a id="the-62073-04-version"></a>
### The 620.73.04 version

On 2026-12-10 the fork's `main` moved to NVIDIA's 620.73.04: a port by Rooster-Cogburn77 (merged as `739ea202`), then
two commits by the fork owner (`c60a1fb7`: the scripts can load the new build beside an installed older one, and
`ec96e9d9`: a build check for kernel 7.0's renamed dma-buf functions). It was reviewed on 2026-12-11 the same way as
above. NVIDIA's tag `620.73.04` is commit `a4b95f6a2db0bba10ccaccef79190a3c18dcf14a` (checked against NVIDIA's
repository), and it is an ancestor of the fork's `cfcccdcdfaaf35382aaf445d849cee5285ba4913`. Everything that is not
NVIDIA's code is this diff:

```bash
git diff a4b95f6a2db0bba10ccaccef79190a3c18dcf14a cfcccdcdfaaf35382aaf445d849cee5285ba4913
```

It touches 136 files and has no binary files. Compared file by file with the 615 diff reviewed above (the lines each
change adds and removes):

- **115 files carry exactly the change reviewed on 615.**
- **1 change is gone:** the fork's hugepage lines in `osapi.c` (`RmGetMmapPteArray`), which 620's restructured
  function no longer needs. That function is now NVIDIA's own code.
- **21 files differ, each by a few lines:**
  - `nv-dma.c`: a call passes 620's new `dma_attrs` argument.
  - `os-mlock.c`: 620 unpins pages with NVIDIA's batched helper; the fork passes it the page array's own entry count,
    as it did on 615. The hugepage pinning is still off unless you set its module option.
  - `nv_gpu_ops.c`: the fork's fix that released two locks before an error return is gone, because NVIDIA's 620
    code releases them itself (`goto cleanup_locks`).
  - `io_vaspace.c`: two debug assertions become warnings.
  - `g_virt_mem_allocator_nvoc.c`: the chip mask that turns on BAR1 P2P mappings for Ampere and Ada is the same one
    NVIDIA's own 620 code uses for exactly those chips, in 29 places; the other half of the condition follows 620's
    renumbered chips.
  - `nv-linux.h`: the fork's CXL guard is in NVIDIA's 620 code now, so the fork no longer changes it. `p2p_api.c`: a
    blank line. `virtual_mem.c`: a debug log line's fields follow 620's renamed structure, and an inactive
    commented-out block is gone.
  - `conftest.sh` and three `nvidia-uvm` files: a build-time check that tells kernel 7.0's renamed dma-buf function
    and callback apart (the same fix Canonical ships in Ubuntu's packages).
  - Scripts: the driver version reads 620.73.04. `p2p-load.sh` refuses to load from another build's boot install and
    says how to get from it to this one. `p2p-check.sh` picks which checksums to compare when that kind of trial build
    is loaded (read-only). The stop file the scripts already write also gets a `blacklist` line per module.
  - The README and the scripts' stand-in tests.
- The red-flag searches above find the same lines in the 620 diff as in the 615 one, all reviewed there. No zero-width
  or bidirectional Unicode.

**Verdict for 620.73.04: no malicious code found.** The six risks above apply unchanged.

## Also reviewed: aikitoria's `libcuda` patch script

The first route in [mixed-generations.md](mixed-generations.md) runs `patch-libcuda-p2p.py` from
[aikitoria/open-gpu-kernel-modules](https://github.com/aikitoria/open-gpu-kernel-modules) at
`1650e67d6798b88b5184099716002356ea450c9c` (a pinned submodule; its version for NVIDIA's 620 libraries, reviewed
2026-12-11). It is 118 lines of Python with only the standard library: it reads the file named on its command line,
finds three byte patterns (each must match exactly once, or it stops), changes one branch in each (two `je` to `jmp`,
one near `je` to `nop; jmp` with the same target), and writes that same file. No network, no other files, no
processes. The 615 version reviewed before (`efed6748b6e7bfc81273f61c148554aa5944e107`, 133 lines, four patterns) did
the same with four `je`. The guide runs it on [a copy of `libcuda`](glossary.md#the-shim-the-patched-copy-of-libcuda), never on the
system library.

## Re-checking a newer version

If the fork moves to a newer driver, repeat the same scoping: find NVIDIA's official tag commit, confirm it is an
ancestor of the fork's HEAD (`git merge-base --is-ancestor <tag-commit> HEAD`), and review only that diff.
