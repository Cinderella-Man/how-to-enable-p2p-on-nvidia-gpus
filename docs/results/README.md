# Results

- **What you find here:** every measurement behind the guides, with the machine and the date. Successes and failures
  both.
- **In short:** with one model split across the cards, llama.cpp read prompts 5 to 24 % faster with P2P than through
  system RAM on my machines, and 3.2 times faster on one reader's server board. Generation gained less: up to 7 % on
  RTX 3090s. vLLM on two RTX 3090s gained 10 % for one chat and 26 to 36 % for 32 or more chats at once; on other
  machines it ranged from slower to 32 % faster. Layer split gained nothing, and Strata read prompts more slowly over
  P2P. The integrity test compares every byte, and it passed on every setup marked verified.
- **Who it is for:** you own cards or a board like the ones measured and want to know what to expect, or you want to
  check the number behind a claim.

## Where to look

| You want | Page |
|---|---|
| A machine like yours, mine or a reader's, working or not | [reports/](../../reports/README.md): one file per machine, named after its hardware |
| Readers' machines at a glance | [outside-reports.md](outside-reports.md): the table of readers' reports |
| My own machines at a glance | [setups.md](setups.md): the table of my setups |
| llama.cpp across several cards | [llama-cpp.md](../llama-cpp.md) and [three-cards.md](../three-cards.md#results) |
| The data exchange itself, P2P off against on | [benchmarks.md](../benchmarks.md) and [benchmarks/vllm](../../benchmarks/vllm/README.md): NVIDIA's tools and vLLM, P2P off against on |
| What was done on the test rig, in order | [test-rig-session.md](test-rig-session.md): what was done on the test rig, in order |
| A yes or no for your cards, or for your board | [compatibility.md](../compatibility.md), [boards.md](../boards.md) |

To add your own machine, working or not: [add your report](../../reports/README.md#add-your-report).

### What P2P changed on that rig

Without P2P, every transfer between the two cards makes a detour: GPU -> the computer's main memory -> the other GPU.
With P2P, one card writes straight into the other's memory. **The slots set the numbers:** one card sits in the B550
board's chipset slot, PCIe 3.0 x4 (about 3.3 GB/s each way at most), the other in a CPU slot, PCIe 4.0 x16, so every
route between them is capped by the x4 link. Two cards on PCIe 4.0 x8 CPU lanes copied 13.1 GB/s with P2P
([three cards](../three-cards.md)). Without P2P -> **with P2P**:

| | RTX 3090 pair | RTX 3080 pair | |
|---|---|---|---|
| Delay for one GPU to send a copy to the other | 19 -> **1.5 µs** | 19 -> **1.4 µs** | about 13x less |
| Both GPUs sending to each other at the same time | 3.49 -> **5.52 GB/s** | 3.50 -> **5.46 GB/s** | +56-58 % |
| Syncing a model split across both GPUs: they add up their partial results ¹ | 1.88 -> **2.75 GB/s** | 1.85 -> **2.72 GB/s** | +46-47 % |
| Collecting each other's data, so each GPU has a full copy ² | 1.61 -> **2.74 GB/s** | 1.57 -> **2.71 GB/s** | +70-73 % |
| Errors in 1.5 TB of GPU-to-GPU test copies | **0** | **0** | |

The latency figures are the average of both directions.

¹ NCCL `all_reduce`: when one model runs split across two GPUs, each computes half of every layer, and after the layer
the two halves are added up so both GPUs have the result. ² NCCL `all_gather`: each GPU holds a different chunk (for
example its half of the weights), and afterwards each has all of it. NCCL is the library that PyTorch, vLLM and most
multi-GPU software use to move data between GPUs.

These are speeds of the data exchange itself, **not** of a whole AI workload: how much faster a model runs depends on
how much of its time it spends exchanging data. (On upstream's own two-GPU machine, vLLM generated tokens anywhere from
no faster to 32 % faster, depending on prompt length. On this rig's Turing pair it was 1 % faster:
[benchmarks/vllm](../../benchmarks/vllm/README.md).) Absolute speeds on this rig are also held back by one card sitting in a slow x4 slot; with
both cards on CPU lanes they are several times higher. Full numbers and how to measure them:
[docs/benchmarks.md](../benchmarks.md).

## Status of each step

How each step of [the procedure](../procedure.md) was verified.

| Steps | Status |
|---|---|
| 1-16 (driver, CUDA, build from the fork, trial load, integrity test, boot install, reboot) | **Verified 2026-11-23, twice, with driver 615.71.09.** With driver 620.73.04, which the procedure installs since 2026-12-11, the steps have not been followed in order from a fresh install: see the `cfcccdc` entry below for what ran, including an AI agent's run on an installed machine on 2026-12-18. First on the original test rig (installed as 24.04, upgraded to 26.04). Then on the same machine **freshly installed with Ubuntu 26.04.1**, as a blind run: a reader with only this repository followed the steps in order. That run found two gaps, both fixed in this version: `git` was missing in step 6, and the initramfs needed step 16a. In both runs the integrity test passed (264 cases, 1.4 TiB byte-exact), and P2P came up by itself after every reboot, including with Ubuntu's default udev rules and `nvidia-persistenced`. |
| 4b (BAR1 with geforce-bar1-resize, every card) | The same commands as [turing.md](../turing.md) T1-T3, verified at boot with two Turing cards on the test rig; on RTX 3090s whose vBIOS stops at 256 MB run once by hand on another machine ([three-cards.md](../three-cards.md#bar1-on-cards-without-resizable-bar)), and at boot in outside reports ([the reports](../../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md)). Step 4b as written ran on the test rig on 2026-11-28 with a Zotac RTX 3080 12 GB behind the chipset (Re-Size BAR Support off in the BIOS): 256 MB at boot, 16 GB after the reboot, also through the forced `0x610` route; the driver started on it, 0 Xid. The same day on an RTX 4080 SUPER (Ada) on another machine, on a CPU slot, Re-Size BAR Support off: 256 MB at boot, 16 GB after the reboot by the plain resize, the driver started on it; `0x610` run by hand on it also gave 16, 32 and 64 GiB ([the fork's hardware.md](https://github.com/Cinderella-Man/geforce-bar1-resize/blob/main/docs/hardware.md#ada-0x610-on-an-rtx-4080-super-ad103)). |
| 17-18 (updates, rollback) | Taken from the upstream scripts and README. Step 17 verified for a new kernel on 2026-11-30 (three RTX 3090s, a second installed kernel standing in; a real kernel update through apt was not run). Step 18 run with `--live` back to stock on 2026-11-28. |

### What ran at each pin of the fork

The guide pins one commit of the patched driver's fork. The pin has moved since the runs above. Each move, with what
ran at it:

- **`25c929e`**: an opt-in driver key, off unless set.
- **`b70b69c`**, on 2026-11-25: two fixes from an outside report
  ([step 9](../procedure.md#9-what-the-fork-changes-compared-to-upstream-nothing-to-do)), tested on three RTX 3090s on
  another machine as a trial load ([three-cards.md](../three-cards.md)).
- **`d8f11e2`**: two more from a second outside report. Cards on two Intel CPU sockets are refused as in NVIDIA's own
  driver, and the integrity test tells a slow pair from a hung one. `acd74cf`'s driver change compiles and has not run
  on a GPU; with the cards on one socket it changes nothing.
- **`9f80306`**, on 2026-11-28: `p2p-check.sh` without `--integrity` ends in `SETUP OK, DATA NOT CHECKED` instead of
  `ALL PASS`; text only, checked with the fork's stand-in tests.
- **`4361112`**: cards on two root ports of an Intel desktop or laptop CPU are refused, because such a CPU does not
  route peer reads; the GA102 cards with passing integrity tests are verified; the original repository's compatibility
  reports. `e067c4a`'s driver change has run on an AMD board only, where it changes nothing (no pair refused, below);
  its Intel desktop and laptop path has not run on a GPU.
- **`85929ec`**: scripts and the integrity test only. A boot install that works on Debian's kernel versions, checks
  that the next boot loads it, and the values a failed transfer read. **Run at this pin on 2026-11-28** on three RTX
  3090s on another machine (AMD X570, one card behind the chipset, kernel 7.0.0-44, kmod 34.2), everything but the
  reboot: steps 8-14 (the trial load, `topo -p2p r` `OK` on all three pairs, 0 pairs refused, the integrity test `ALL
  PASS` on all three pairs, 264 cases each), then step 16b (`/etc/depmod.d/p2p.conf` with the anchored kernel field,
  every module resolving to `updates/p2p`, `p2p-check.sh`'s new check passing), every module unloaded and loaded again by
  `modprobe` from the install (my build, with its options; `ALL PASS` again), and step 18 with `--live` back to stock.
  The whole procedure has not been re-run with this pin. **On 2026-11-30 the same machine took this build for good**,
  with VRAMShare's `nvidia-drm` change in it ([16c](../procedure.md#16c-vramshare-too-one-build-one-install)): the
  integrity test `ALL PASS` on all three pairs, the boot install and a reboot (geforce-bar1-resize at boot, the build
  loaded once, `p2p-check.sh` `SETUP OK`).
- **`13533a2`**: scripts only. The verified cards are named by their device id, where every one was called "RTX 3080
  20GB"; `p2p-install.sh` warns when installed 615 packages are not held; shellcheck 0.11 clean. Checked with the
  fork's stand-in tests (34 cases pass, run as a normal user) and its preflight on the three-card machine (`RTX 3090`
  for each card, `the 22 installed 615 packages are held`); the driver code is `85929ec`'s.
- **`cfcccdc`**, the pin from 2026-12-11 to 2026-12-18: the same changes on NVIDIA's 620.73.04, a port by a reader
  ([security review](../security-review.md#the-62073-04-version)). **Run on 2026-12-11** on the three RTX 3090s on the
  X570 (Ubuntu 26.04.1, kernel 7.0.0-48): the way up from the 615 install ([procedure step
  17](../procedure.md#from-61571-09-to-62073-04)), the build with VRAMShare's `nvidia-drm` change in it, the trial load,
  the integrity test `ALL PASS` on all three pairs, the boot install and one reboot. **Run on 2026-12-18** on the B550
  test rig with an RTX 3060 (CPU slot) and an RTX 3090 (chipset slot), Ubuntu 26.04.1, kernel 7.0.0-48, by an AI agent
  with only this repository, following `SETUP-WITH-AI.md` on an installed machine that ran NVIDIA's closed 580.178.04
  with its packages held: steps 3 (from the held 580, the way step 3 now describes), 5 to 16 (step 2 skipped on the
  owner's word; steps 1, 4 and 4b found done), the trial load with the opt-in, box T5's shim, the integrity test `ALL
  PASS` (264 cases, 3.28 / 2.92 GB/s, both ways at once 5.47), the RTX 3060's opt-in for every boot, the boot install
  and one reboot: `p2p-check.sh` `SETUP OK`, the driver loaded once from `updates/p2p`, CUDA peer access through the
  shim. Where the pages held the agent up (27 places), they now say what it needed ([CHANGELOG](../../CHANGELOG.md)).
  Then a second reboot, the integrity test on the boot install `ALL PASS` (264 cases, 3.28 / 2.98 GB/s, both ways at
  once 5.54), and step 18 (`p2p-fallback.sh --yes`, the 620 packages swapped back for the held closed 580): the stock
  driver after the reboot. **Not run at this pin:** the procedure in order from a fresh install (step 3's fresh install
  of the 620 packages, step 16a on a fresh install), a build without VRAMShare's change, two RTX 3090s or two RTX 3080s
  on the B550 test rig, the Turing boxes, and the two-generation boxes (their `libcuda` script was applied to a copy of
  620.73.04's library, not run on a mixed pair).
- **`35e997e`**, the pin since 2026-12-18: scripts only, the driver code is `cfcccdc`'s, so its runs above hold.
  `p2p-check.sh --integrity` ends in `NO P2P ON THIS MACHINE` when the driver refuses every pair by design; the
  integrity test's build finds `/usr/local/cuda` under `sudo` and takes the newest toolkit the driver runs;
  `p2p-enable.sh` counts no integrity PASS made before the build, and prints the one it counts. Checked with the fork's
  stand-in tests (every case of the changed scripts passes); not yet run on a machine.

<a id="drmshares-nccl-fork-against-p2p"></a>
## VRAMShare's NCCL fork against P2P

From the [README](../../README.md#when-p2p-is-not-possible-vramshare)'s comparison; the measurements are in VRAMShare's repository.

**Use P2P whenever your pair has a route**: it works for every CUDA program (NCCL, PyTorch, vLLM) and needs no change
to them. On an Intel CPU, NCCL needs one variable,
[`NCCL_P2P_LEVEL=PHB`](../troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access). On two RTX 3090s on
the CPU lanes of one AMD board,
[`NCCL_P2P_READ_ENABLE=1`](../troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)
made it faster; on two readers' machines it made llama.cpp's prompts slower.

Where no P2P route exists or none fits, the companion repository
**[VRAMShare](https://github.com/Cinderella-Man/vramshare)** (experimental, like everything in it) shares video memory
between the two cards instead: one opt-in option in `nvidia-drm` on NVIDIA's own driver (580, 595, 615 or 620). That
one module is rebuilt; the rest of the driver and `libcuda` stay as they are. It is **not P2P**. Vulkan programs use it directly, and llama.cpp can, for one model
split across both cards. CUDA programs reach it through VRAMShare's NCCL fork
([nccl.md](https://github.com/Cinderella-Man/vramshare/blob/main/docs/nccl.md)), which since 2026-11-29 also serves
programs with one process per GPU (PyTorch DDP, vLLM); without the fork they keep going through system RAM.

How the two compare where both run:

- P2P needs no fork and is the fastest on small transfers (an LLM writing its answer).
- On large transfers the fork came close to real P2P when writing into the other card (94-99 % on three RTX 3090s).
- Between two RTX 3090s on CPU lanes, where it chooses to read from the other card instead, it passed P2P: 107 % on
  vLLM's prompts, 103-104 % in GPT training, 95-98 % writing the answer
  ([read or write mode](https://github.com/Cinderella-Man/vramshare/blob/main/docs/nccl.md#read-or-write-mode-chosen-by-the-fork)).
- Stock NCCL over P2P gets the same on that pair by reading too: `NCCL_P2P_READ_ENABLE=1`. It is that pair's result,
  not a rule for every machine with cards on CPU lanes
  ([troubleshooting](../troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)).
- The fork can also stand in for NVIDIA's NCCL over P2P itself: since its release `v2.32.7-vramshare.2` it is not
  slowed by cards that were idle when NCCL started, and its smallest all-reduces were 20-25 % quicker. llama.cpp and
  GPT training ran as fast as with NVIDIA's NCCL on three RTX 3090s
  ([three-cards.md](../three-cards.md#nccl-and-cards-that-were-idle-at-the-start-2026-12-01)).
- With RTX 30 cards only, its release `v2.32.7-vramshare.3` is faster than NVIDIA's NCCL over P2P: it adds two cards'
  mid-sized all-reduces with a kernel of its own (up to 37 % faster) and reads where every pair qualifies. On two
  RTX 3090s llama.cpp generated 3 % faster and read prompts 2 % faster, on three generation 2 % faster
  ([procedure](../procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p)).
- Its release `v2.32.7-vramshare.4` adds small all-reduces with a quicker kernel of its own: against NVIDIA's NCCL
  38-46 % faster on two RTX 3090s and 40-45 % on three; llama.cpp generated 5 % faster on two and 8 % faster on three,
  prompts level ([VRAMShare's report](https://github.com/Cinderella-Man/vramshare/blob/main/docs/results/nccl.md#release-4-final)).

## Where each troubleshooting entry came from

Every entry in [troubleshooting](../troubleshooting.md) says where it was found. The entries stand in the order they
came up, on the test rig unless noted. By source:

- **The test rig.** The `static BAR1` and initramfs entries showed up only on a fresh Ubuntu 26.04 install. The two
  `Turing:` entries showed up only with Turing cards ([turing.md](../turing.md)). The machine reset came with vLLM on
  the Turing pair, two different chips ([benchmarks/vllm](../../benchmarks/vllm/README.md)). `invalid device ordinal`
  came from a display card on a mining riser that failed to start.
- **A machine with two Tesla V100s**: the `IO_PAGE_FAULT` entry ([pascal-and-volta.md](../pascal-and-volta.md)); its
  Intel form, `DMAR`, from an outside report with Tesla P40s.
- **Outside reports on Intel boards**: reads returning `0xffffffff`, and NCCL not using P2P (checked on the test rig).
- **An outside report with four RTX 2080 Ti on an Intel X79 board**: the board's 64-bit window, leftovers of Ubuntu's
  prebuilt modules, settings the driver swap drops, and memory with three or more cards.
- **An outside report with five RTX 2080 Ti on a four-socket server**: P2P between two CPU sockets, the integrity
  test's time limit and the driver's log line for a card whose window was not grown.
- **A reader's machine lent to me, with a Tesla M40 and a Tesla P100**: NCCL stopping at the start on a Maxwell card.
- **An outside report with six RTX 2080 Ti 22 GB behind a PCIe switch**: a card locking under long P2P transfers on
  driver 620.73.04 (`TLB invalidation failed`, then `GPU is probably locked`).
- **[Two RTX 3060s on an X79](../../reports/xeon-e5-1680v2_huananzhi-x79-zhizun_2x-rtx3060-ga106.md)**. A monitoring service
  reloaded the stock modules during the swap (`nvidia-uvm.ko: File exists`).
- **Other outside reports**: `OK` with nothing arriving between two cards behind one chipset, an RTX 50 card with
  16 GB whose copies lose their data, a card that stays in P2 after the integrity test, and other modprobe.d lines
  that stop `p2p-install.sh`.
- **An outside report with two RTX 5090s on Ubuntu 22.04**: driver options that did nothing until the initramfs was
  rebuilt.
- **VRAMShare's boot install meeting this guide's**: the entry on `zz-vramshare.conf`. The two installs refuse each
  other.
- **The three RTX 3090s on an X570** ([three-cards.md](../three-cards.md)): NCCL reading instead of writing over
  P2P, and NCCL slower when the cards were idle at its start.
- **The RTX 3060 + RTX 3090 on a B550**
  ([report](../../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)): step 3's `apt` stopping
  on held packages, met by an AI agent setting the machine up, and NCCL hanging with `NCCL_P2P_USE_CUDA_MEMCPY=1`.
