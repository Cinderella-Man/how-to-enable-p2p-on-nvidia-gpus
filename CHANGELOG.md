# Changelog

- **What you get:** what changed when, newest first: the procedure, the fork it pins
  ([Cinderella-Man/geforce-dynbar1-p2p](https://github.com/Cinderella-Man/geforce-dynbar1-p2p)) and these pages.
- **Who it is for:** you set P2P up a while ago and want to know what is new, or you want the date of a change.
- **How to use it:** the guides describe the current state only; the dates live here. Each pin's full story, with
  what ran at it: [results](docs/results/README.md#status-of-each-step) and the
  [security review](docs/security-review.md).

## 2026-12-25

- The [RTX 5080 and RTX 5060 Ti 8 GB report](reports/ryzen7-9800x3d_msi-mag-x870-tomahawk-wifi_rtx5080_rtx5060ti-8gb-chipset.md#how-basalt-read-the-prompt-2026-12-24)
  now shows how Basalt copied weights for long prompts. With the chip shim it chose direct copies.
  Without it the weights went through system RAM. The cause of the slowdown is still open.

## 2026-12-23

- A reader tested [an RTX 5080 and RTX 5060 Ti 8 GB on an MSI X870 Tomahawk](reports/ryzen7-9800x3d_msi-mag-x870-tomahawk-wifi_rtx5080_rtx5060ti-8gb-chipset.md)
  with P2P on and off, then tested the RTX 5080 alone. With both cards, Basalt read about 70 % fewer tokens
  per second at 32K and 64K with P2P on. Conversation speed barely changed.

## 2026-12-22

Four readers sent [reports](docs/results/outside-reports.md) from their own machines.

- [Two RTX 3060 12 GB (GA106) on a Huananzhi X79 ZHIZUN](reports/xeon-e5-1680v2_huananzhi-x79-zhizun_2x-rtx3060-ga106.md)
  copied at 10.29 / 10.28 GB/s. NCCL ran 21 % faster at 1 GiB than on the stock driver.
- [An RTX 5080 + RTX 5060 Ti 8 GB on an MSI MAG X870 TOMAHAWK WIFI](reports/ryzen7-9800x3d_msi-mag-x870-tomahawk-wifi_rtx5080_rtx5060ti-8gb-chipset.md)
  copied at 2.46 GB/s into the chipset card and 6.17 GB/s out with the chip shim.
- [Two RTX 3090s on an ASUS ROG STRIX X570-F GAMING](reports/ryzen9-5950x_asus-rog-strix-x570-f-gaming_2x-rtx3090.md)
  generated 12-24 % faster per user in vLLM with its own all-reduce.
- [Four RTX 3080 20 GB on a Huananzhi H12D-8D](reports/epyc-7452_huananzhi-h12d-8d_4x-rtx3080-20gb.md)
  passed on all six pairs after the engine stopped. With a model loaded the machine reset.

## 2026-12-21

- **Turing cards with driver 620.73.04, said where a reader looks first**: the README, the compatibility table and
  the setup page named only my own runs (615.71.09). They now name the one run there is with 620.73.04, a reader's six
  RTX 2080 Ti, and its limit: a card locked at large llama.cpp batches.
- **[SETUP-WITH-AI.md](SETUP-WITH-AI.md) no longer recommends `-ub 2048` for every card**: RTX 30 cards only. RTX 20
  and GTX 16 cards stay at llama.cpp's default, because of that lock.
- **Step 16a's look into the initramfs runs with `sudo`**, in the procedure and in troubleshooting. On a fresh Ubuntu
  26.04 a normal user cannot read the initramfs, so the line printed `none` whatever was in it.
- **The setup page no longer says nobody checked RTX 3060s**: they work on my test rig and in three readers' reports.
  The other cards that need the opt-in are still not tested.
- **compatibility.md points cards that need the opt-in to the procedure's own step**, not to the driver fork's
  README.
- **The way up from 615.71.09 names the security reason**: 620.73.04 has NVIDIA's fix for CVE-2026-65152, and NVIDIA
  lists no fixed 615 version.
- **Smaller corrections**: the count of readers' reports (sixteen, from fifteen machines), which numbers of
  three-cards.md ran with 620.73.04, which test programs run GPU kernels, and who wrote the fork's eighteen commits in
  the security review.

## 2026-12-20

- **Release `v2026.12.20.2`**: the entry below, on the pages only. The pages clone `v2026.12.20.2`; the driver
  build is the same as in `v2026.12.19` and `v2026.12.20`, so a machine set up from either needs nothing, and with
  VRAMShare's NCCL fork the download is still its release `.8`.
- **The pages name the cards that go to VRAMShare**: the procedure (a GTX 10 card or a Tesla V100 beside a card of
  another generation, two cards on an Intel Core CPU), intel.md (VRAMShare's cases, the Intel Core one among them), the
  setup page's two-generation card and tools/README.md (`p2p_iomem.cu` is route 2 of mixed-generations.md).
- **Release `v2026.12.20`**: everything below, and the 2026-12-19 changes listed above the first release. The pages
  clone `v2026.12.20`; the driver build is the same as in `v2026.12.19`, so a machine set up from it needs nothing,
  and with VRAMShare's NCCL fork the download is its release `.8`.

- **VRAMShare's NCCL fork lets go after a process dies** (release `v2.32.7-vramshare.8`). Its one-shot all-reduces
  over P2P waited for a dead process's data with no way out, so `ncclCommAbort` in the others never returned, and after
  `ncclCommShrink` with `NCCL_SHRINK_ABORT` the waiting call never finished. On two RTX 3090s the abort now returns in
  0.5-0.7 s where release `.7` still waited after 30 s
  ([troubleshooting](docs/troubleshooting.md#nccl-fork-the-other-processes-hang-after-one-died)).

- **`NCCL_VRAMSHARE=0`: NVIDIA's NCCL from the fork's library** (release `.8`), to rule the fork out when something
  goes wrong; `NCCL_ALGO` and `NCCL_PROTO` turn its one-shots off too ([the procedure](docs/procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p)).

- **A CUDA graph of hundreds of NCCL calls in one process that drives several cards** never finishes when one thread
  launches the cards' graphs one after the other, with NVIDIA's NCCL as with the fork: launch each from its own thread
  ([troubleshooting](docs/troubleshooting.md#one-process-several-cards-a-cuda-graph-of-hundreds-of-nccl-calls-never-finishes)).

- **`which-setup.py --test` checks the pairs that take VRAMShare too**, run from a clone of VRAMShare, where it builds
  VRAMShare's copy test and has each card write 64 MiB into the other through VRAMShare. Run from this repository, it
  says where to run it. Pairs with CUDA P2P get the same copy check as before.

## 2026-12-19

- **`which-setup.py` says when VRAMShare has not run on your cards, and its report lists AMD and Intel cards.** A
  VRAMShare plan for an RTX 40, H100 or RTX 50 card now says it is not tested (one reader's RTX 4090 + RTX 3060 is
  the only such pair so far). `--report` puts an AMD or Intel card in the cards row, the title and the file name by its
  chip, with its model left to fill in.
- **[SETUP-WITH-AI.md](SETUP-WITH-AI.md)**: the agent removes the temporary sudo rule whenever it ends, not only
  after a finished setup, and the plan it shows names everything steps 3 and 4b change (the old driver's removal, the
  apt holds, geforce-bar1-resize's installer).
- **`which-setup.py` sees AMD and Intel cards.** With one NVIDIA card beside an AMD card or an Intel Arc card it said
  "One GPU: nothing to share". It now lists the other card and names VRAMShare, which shares VRAM between them; a
  processor's integrated graphics do not count. [SETUP-WITH-AI.md](SETUP-WITH-AI.md) has the row for it.
- **First release: `v2026.12.19`** ([releases](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/releases)).
  The procedure, SETUP-WITH-AI.md, pascal-and-volta.md and benchmarks.md now clone it (`git clone --branch
  v2026.12.19`), and the README and the procedure fetch `which-setup.py` from it with `curl -f`. Before, they took
  `main`, and without `-f` an error page was saved as the script. The setup page tells an AI agent to check out the
  newest release, and the issue form asks which one you followed. The daily check fails when a page clones `main` or
  names anything but the newest release.
- A daily [check](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/actions/workflows/check.yml) ([.github/workflows/check.yml](.github/workflows/check.yml), [tools/ci](tools/ci)), with no
  GPU: `which-setup.py` on 14 made-up machines with what each must and must not be told (the RTX 5060 Ti + RTX 4060 Ti
  above among them: the old script fails six of the cases); every link into this repository and into VRAMShare;
  the driver version and the pins named in the README, SETUP-WITH-AI.md, `which-setup.py`, index.html and the
  results and security-review pages against [the procedure](docs/procedure.md), and the geforce-bar1-resize pin
  against VRAMShare's.
- [`tools/which-setup.py`](tools/which-setup.py) no longer calls CUDA P2P impossible for two generations of
  Turing or newer cards. A reader's RTX 5060 Ti + RTX 4060 Ti, on aikitoria's patched driver with its `libcuda`
  patch, had CUDA P2P working, and the script said so in one line and called it impossible in the next. Where CUDA
  offers P2P between two generations it now answers CUDA P2P (a patched `libcuda` is in place); where it does not,
  it names aikitoria's patched driver for RTX 30, 40 and 50 cards beside VRAMShare.

## 2026-12-18

- [Six RTX 2080 Ti 22 GB behind a PEX88064 switch on a Huananzhi X99-F8](reports/xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064.md), a reader's report and the
  first Turing machine on driver 620.73.04: P2P on all 15 pairs, and llama.cpp across all six generated about a third
  faster than through system RAM at `-ub 768`. At `-ub 1024` a card locked under the long transfers and needed a
  reboot: a new [troubleshooting entry](docs/troubleshooting.md#a-card-locks-under-long-p2p-transfers-tlb-invalidation-failed-then-gpu-is-probably-locked) by its kernel-log lines, with
  the way round. [turing.md](docs/turing.md) and [compatibility.md](docs/compatibility.md#six-rtx-2080-ti-22-gb-behind-a-pex88064-switch-on-a-huananzhi-x99-f8)
  have the machine.
- [Three RTX 3060s (GA104), two behind the chipset of a Gigabyte X570 UD](reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_2x-rtx3060-ga104-chipset.md),
  a reader's report: P2P between the two chipset cards without the shim, and llama.cpp across them read prompts 14 %
  faster than through system RAM and generated 4 % faster. VRAMShare's NCCL fork with nothing set kept P2P and
  generated another 7 % faster, with 4 % less GPU energy per token: the first measurement of
  [step 15](docs/procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p)'s fork outside my machines, now beside
  its RTX 3090 numbers. [compatibility.md](docs/compatibility.md#three-rtx-3060s-ga104-two-behind-the-chipset-of-a-gigabyte-x570-ud) has the new layout, and the earlier
  layout's report points to it.
- [A Maxwell card: NCCL stops at the start](docs/troubleshooting.md#a-maxwell-card-tesla-m40-nccl-stops-at-the-start): a Tesla M40 has no CUDA memory pools,
  which NCCL 2.23 to 2.31 (PyTorch 2.14 ships 2.29.3) set up when they start, and NVIDIA's NCCL builds carry no
  Maxwell code. NCCL 2.32.7 built for the M40 with a CUDA 12 toolkit, loaded in place of PyTorch's, works: an M40 +
  Tesla P100 all-reduce came out right, and DDP across both left the weights identical.
- **llama.cpp with two different cards: which split for which job.** On an RTX 3060 + RTX 3090, llama.cpp's default
  layer split read long prompts 1.7-1.8 times as fast as tensor split, and `-sm tensor -ts 3/1` (the bigger card taking
  three quarters) answered a chat 47-57 % faster than layer split, with P2P adding about 20 % to prompts. At the even
  split P2P was 9 % slower than without:
  [llama-cpp.md](docs/llama-cpp.md#two-different-cards-which-split-for-which-job), [procedure step
  15](docs/procedure.md#llamacpp-build-it-with-nccl). A troubleshooting entry for NCCL hanging with
  `NCCL_P2P_USE_CUDA_MEMCPY=1`.
- **The RTX 3060 + RTX 3090 report:** a second reboot with the boot install, the integrity test `ALL PASS` on it, every
  llama.cpp split and ratio, and Blender's "Distribute memory across devices", which the chip shim makes appear and
  which rendered 65 times slower with one card behind the chipset
  ([the report](reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)).
- **The fork's scripts fixed where the AI agent's run tripped on them; the pins move.** The fork's pin is now `35e997e`
  ([step 8](docs/procedure.md#8-get-the-patched-driver-source); scripts only, the driver code is `cfcccdc`'s):
  step 14's integrity test builds with the newest CUDA toolkit the driver runs, from `/usr/local/cuda` too, so
  `sudo contrib/p2p-check.sh --integrity` needs no `NVCC=` any more; step 16's `p2p-enable.sh` counts no integrity
  PASS made before the build and prints the one it counts. geforce-bar1-resize's pin is now `0fe3e4b` (step 4b): it no
  longer notes "RMForceStaticBar1=0 verified on 615.71.09 only" on 620.73.04. The workaround lines in steps 5, 14
  and 16, troubleshooting and `SETUP-WITH-AI.md` are shorter.
- **The procedure and `SETUP-WITH-AI.md` after an AI agent's run.** An AI agent with only this repository took an
  RTX 3060 + RTX 3090 machine from NVIDIA's closed 580 to P2P at every boot (integrity test `ALL PASS` on the trial
  load, then `SETUP OK` after one reboot; an installed machine, not a fresh install:
  [the report](reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)). Where it stopped or
  guessed, the pages now say what it needed:
  - [Step 3](docs/procedure.md#coming-from-another-driver-branch-580-595-): the way from a held driver of another
    branch (580, 595, ...): release the holds with a pattern that takes held packages (`dpkg -l` marks them `hi`, not
    `ii`), look first with `apt-get -s`, then one `apt install -y` that puts 620 in and takes the old branch out.
    Step 17's release lines found no held package before; they and every hold line take `hi` now.
    `which-setup.py` prints this route when it sees held packages of another branch; a troubleshooting entry for
    `nvidia-kernel-common-620 Conflicts nvidia-kernel-common`.
  - [Step 16](docs/procedure.md#cards-that-need-the-opt-in): one ordered list for a card that needs the opt-in (an
    RTX 3060 and every RTX 30 card that is not GA102, and Turing cards): the integrity test on the trial load,
    `p2p-enable.sh --yes`, udev and `nvidia-persistenced` back, the install, and the checks after the reboot
    (`RMDynBar1P2PEnable running '1' next load '1'`). T6 follows the same list. `which-setup.py` shows the opt-in as
    a line of its own.
  - Two different chips: box T5's title and text name the RTX 3060 + RTX 3090; its integrity command takes your own
    map; step 11c explains the GA102 + GA106 output; step 15 has the checks with the shim (and says why
    `which-setup.py --test` keeps `[to do] the chip shim`); `SETUP-WITH-AI.md` names the boxes, keeps them in its
    progress file, and reminds the owner that every CUDA program needs the shim's two variables.
  - CUDA 13.5's `nvcc`: step 5 gives the expected version line; commands sent over SSH and `sudo` do not see the
    `PATH` line, so step 14 names the compiler (`sudo env NVCC=/usr/local/cuda/bin/nvcc ...`).
  - Step 1 reads the link width against the slot's wiring (a x2 link in a x4 slot: reseat). Steps 2 and 7 on an
    installed machine. Expected lines that differ: `NS` and the `DR` legend line in step 6, step 4b's `already ...,
    skip` lines, step 10's warnings (the rule first). Step 14: the kernel-log check as one `grep` (boot lines such as
    `AER: enabled` are not errors), and why to run the test even when `integrity-pass` holds older PASS lines.
  - `SETUP-WITH-AI.md`: an agent on another computer sending commands over SSH (the way the run went), a root login,
    leftovers from an earlier setup, reboots for a remote agent, and what to do when no program is named.

- [docs/intel.md](docs/intel.md#what-works-instead): another CPU as a row of "What works instead". An AMD CPU or an
  Intel Xeon workstation board makes P2P possible, still with the patched driver and only for a pair it can pair: two
  cards on the same chip, or two chips of one generation with the chip shim (the RTX 3060 + RTX 3090 on a Ryzen 9
  3900X, verified).

## 2026-12-17

- The [three RTX 3060s on an X570](reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md):
  the two cards behind the chipset passed VRAMShare's copy test too; the which-setup picture and `which-setup.py` say
  the X570 passed with P2P and with VRAMShare.
- [reports/TEMPLATE.md](reports/TEMPLATE.md): what to gather for a report, why each thing matters and the command
  that shows it (the CPU and its sockets, the board and its chipset, where each card sits, any PCIe switch, splitter,
  riser or cable), with the report to copy. The issue form asks for each of them, with a box to tick for a switch,
  a splitter, a riser or cable, a chipset slot and two sockets. `tools/which-setup.py --report` prints the new shape,
  CPU and switch rows included, and suggests the report's file name.
- **[reports/](reports/README.md): every machine tried, one file each**, mine and readers', working or not, named
  after its hardware (`<cpu>_<board>_<card>_<card>.md`, with `-chipset`, a PCIe switch or a cable where a card sits
  off the CPU's lanes), with one index grouped by outcome. The reports of `outside-reports.md`, `setups.md` and
  `pascal-and-volta.md` moved there whole; those pages keep their tables and their old links. New files for reports
  that had no section yet: the RTX 5080 + RTX 5060 Ti and the RTX 5070 Ti + RTX 5060 Ti of issue 4, the three RTX
  A2000 of issue 5, the RTX 3070 + Quadro RTX 4000 of geforce-dynbar1-p2p#2, the RTX 4060 Ti pair on a B460, the
  patch author's machine and the eight compatibility reports sent to the patch's original repository, and my RTX 3090
  and RTX 3080 pairs on the test rig.
- [An RTX 3060 with an RTX 3090](reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md), two different RTX 30 chips, on my test
  rig (the RTX 3090 in the chipset slot): verified with the RTX 3060's opt-in and the chip shim
  (`P2P_CHIP_IMPL_MAP=0x170:0x6:0x2`, the map `which-setup.py` prints for this pair). NCCL, PyTorch, llama.cpp, vLLM
  and Strata all ran over P2P, measured against the same models through system RAM. The pattern that reset this board
  on two other pairs ran clean here; vLLM's own all-reduce ran, but 17 % slower with 32 chats.
- Troubleshooting: [a build or vLLM's first start picks Ubuntu's older CUDA 12.4](docs/troubleshooting.md#a-build-or-vllms-first-start-picks-ubuntus-older-cuda-124).
- The README's picture: the shim line says it worked on an RTX 3060 with an RTX 3090 too.
- `tools/which-setup.py` names the chip shim, with its values, for two different RTX 30 chips too (an RTX 3060 on the
  GA106 with one on the GA104: `P2P_CHIP_IMPL_MAP=0x170:0x6:0x4`), as it did for Turing and RTX 50. The README's
  picture adds the shim to the one-generation path, for cards on two different chips. The same files as VRAMShare's.
- [The three RTX 3060s on an X570](reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md):
  a 35B vision model ran split across all three cards over P2P, with the shim; two GA104s in the two chipset slots
  passed the integrity test as well, without the shim.

## 2026-12-16

- Step T2, the USB-C pre-step for RTX 20 and GTX 16 cards, links its own page:
  [how-to-enable-resizable-bar-on-rtx-20-and-gtx-16-gpus](https://github.com/Cinderella-Man/how-to-enable-resizable-bar-on-rtx-20-and-gtx-16-gpus), the large window without P2P.
- `tools/which-setup.py` and the README's picture: two cards behind one chipset name the boards where nothing got
  through (an Intel Z390, an AMD B550) and the AMD X570 that passed, as the pages do since the third RTX 3060 report.
  The same files as VRAMShare's.
- **A reader's report**: two RTX 5090s on NVIDIA's own 615.71.09, no patch
  ([issue 11](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/11)): every `p2p_patterns`
  test `DATA OK` at 25-28 GB/s, both cards reading each other at once included; vLLM tensor parallel 21-24 % more
  tokens per second for many users at once, the first token 13-21 % sooner; the 32 GB cards needed no
  `RMIncreaseRsvdMemorySizeMB` ([report](reports/threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md)).
- Troubleshooting: driver options in `/etc/modprobe.d` that do nothing because the driver loads from the initramfs
  with an old copy of them ([the entry](docs/troubleshooting.md#driver-options-do-nothing-after-a-reboot)); the RTX 50 entry says how to check that
  the options were read.
- `tools/staged_baseline.cu` no longer prints `CUDA peer access` where CUDA only offers it. The tool never turns
  peer access on, so its copies always go through system RAM. The same file as VRAMShare's.
- **Three readers' reports with RTX 3060s**, the opt-in chips, on this guide's patched driver
  ([geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3), [#5](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/5)): three GA106 cards behind a PCIe switch,
  two GA104 cards with one in a B550 chipset slot, and a GA106 with two GA104 on an X570 through the chip shim
  (`P2P_CHIP_IMPL_MAP=0x170:0x6:0x4`, the first two different Ampere chips). The integrity test passed on every pair
  CUDA allowed ([reports](reports/ryzen5-9600_asus-prime-b650-plus_3x-rtx3060-ga106-pex8749_rtx3060-ga104-pex8749.md)).
  The README and compatibility rows for RTX 3050 to 3070 Ti say so; procedure step T5 has the Ampere values, and the
  list of paths at the start of the procedure names the opt-in.
- **Two cards behind one chipset**: on an AMD X570 they passed the integrity test, in that third report. The pages
  that said such a pair never works now name the boards where it failed (an Intel Z390, an AMD B550).

## 2026-12-15: release .7 of VRAMShare's NCCL fork

- The NCCL fork's download in [procedure step 15](docs/procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p) and the
  idle-link troubleshooting entry move to release `.7` (`v2.32.7-vramshare.7`, commit `78f9a014`). Over CUDA P2P it
  keeps cards that all have P2P on NCCL's P2P, also with VRAMShare's option in the patched driver (on two RTX 3090s P2P
  alone was 3-10 % faster from 2 MiB than with VRAMShare's transport added), and on an AMD CPU it now uses P2P among
  three or more cards without `NCCL_P2P_LEVEL` ([three cards](docs/three-cards.md), [troubleshooting](docs/troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)):
  three RTX 3090s, llama.cpp's prompts 1,690-1,710 against 1,354-1,363 tokens/s without the setting, generation 63-64
  against 56.
- `tools/which-setup.py` and `tools/vllm-volta`: the same files as VRAMShare's (release `.7`: nothing to set).

## 2026-12-15: release .6 of VRAMShare's NCCL fork

- The NCCL fork's download in [procedure step 15](docs/procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p) and the
  idle-link troubleshooting entry move to release `.6` (`v2.32.7-vramshare.6`, commit `2be69edb`): release `.5` plus the
  Intel Core CPU change, the same over CUDA P2P. [docs/intel.md](docs/intel.md) names the download instead of a build
  from the fork's branch.
- `tools/which-setup.py`: the same file as VRAMShare's (release `.6`).

## 2026-12-15

- **Linux only, said up front.** The README's title and first screen, its "What it takes", the compatibility page, the
  glossary (Linux only, WSL2, dual boot) and the setup file for AI agents say that this runs on Linux only: not on
  Windows, and not in WSL2 under Windows, where Windows' own driver keeps the cards. On a Windows PC: Ubuntu beside
  Windows (dual boot). A troubleshooting entry covers what WSL2 shows. `tools/which-setup.py` (the same file in both
  projects) stops on Windows and in WSL2 with a line saying why and what works instead.
- **Intel Core CPUs: why there is no P2P, and what works instead.** A reader lent their Core i9-10900KF with an RTX
  3060 and an RTX 3090 in its CPU slots, and every test ran on it. Writes between the cards crossed at 6.6 GB/s, every
  word right; every word read across came back as `0xffffffff`, without an error. The patched driver refused the pair
  (`TNS`), as designed. Forced to allow writes only, the driver said yes, but CUDA gave no peer access. VRAMShare,
  which writes only on such a CPU, made llama.cpp's prompts 11-13 % faster and NCCL 1.5 times as fast as through
  system RAM. New page: [docs/intel.md](docs/intel.md). New: the reader's report, a compatibility entry, a
  troubleshooting entry (`TNS` on an Intel Core CPU), the README's card table and its VRAMShare list, boards.md, the
  glossary, `SETUP-WITH-AI.md`.
- `tools/which-setup.py` (the same file as VRAMShare's): on an Intel Core CPU it names VRAMShare's write-only route,
  the measured numbers, and the NCCL fork from commit `2be69edb` on.
- `docs/procedure.md` checks VRAMShare's option with `sudo cat` (root-only in modules built before 2026-12-15).

## 2026-12-14

- boards.md: on AMD's AM5 chipset (B650, X670, X870), copies into the chipset card ran at about 2.3 GB/s, a third of
  the other direction's speed, in two outside reports (CUDA P2P on an X870, VRAMShare on a B650). `which-setup.py`
  counts driver 590 among VRAMShare's drivers, after a reader ran it there.
- **`which-setup.py` knows the Intel desktop rule.** For two cards on two root ports of an Intel desktop or laptop CPU
  (Core) it no longer names the patched driver. It says that no driver gives P2P in those slots, and names what is
  left: VRAMShare's route (not tested on such a CPU yet) or a PCIe switch with both cards below it. It uses the
  driver's own list of CPU models. A reader showed the gap: their Core i9-10900KF with an RTX 3060 and an RTX 3090 was
  told "Full CUDA P2P", they built the patched driver, and the driver refused the pair as designed
  ([issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10)). boards.md and
  compatibility.md now say that the refusal has run. SETUP-WITH-AI.md has a row for the new answer, and two things
  the script does not know instead of three.
- The pages say what the runs showed, after a review of every headline number against its run:
  - **vLLM on two RTX 3090s: one chat 10 % faster, 32 or more chats at once 26 to 36 % faster**, where the pages said
    "26-37 % faster". That figure compared vLLM's own all-reduce with starts in which NCCL ran in its slow state.
    Against the start at NCCL's usual speed, one chat gains 10 %
    ([the correction](benchmarks/vllm/README.md#correction-2026-12-14-the-first-two-columns-are-mostly-slow-starts)).
  - **llama.cpp built with NCCL: about 4 times on three cards, far less on two.** Without NCCL llama.cpp has an
    all-reduce of its own for exactly two cards and uses generic copies with three or more. NCCL added 4 % on two
    RTX 3090s and 46 % on an RTX 3060 + GTX 1070 Ti ([llama-cpp.md](docs/llama-cpp.md)). The README's line that
    llama.cpp "has since gained its own all-reduce" was wrong: two cards had it all along.
  - **Against llama.cpp's default, layer split, tensor split gains in generation**: about 55 against 28.5 tokens/s
    on my three RTX 3090s, 72.3 against 42.7 on the outside report's server board. Its prompts need the fast
    exchange. The README's table had no layer-split figure beside it.
  - **The "3.2 times" row is one reader's machine**, with another quantisation, batch size and NCCL. The pages no
    longer say that the slots explain it. That report has its own section now
    ([outside reports](reports/epyc-7302_supermicro-h12ssl-i_3x-rtx3090.md)).
  - **`NCCL_P2P_READ_ENABLE=1` is one board's result, not a rule.** It was faster on two RTX 3090s on an AMD X570.
    Two readers who set it with every card on CPU lanes read prompts 45 % and 15 % more slowly. The procedure, the
    [troubleshooting entry](docs/troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)
    and `tools/which-setup.py` now say "time it", and the llama.cpp step says to leave it unset.
  - **Strata: the prompt gain is NCCL through system RAM**, not P2P. P2P adds about 2 % in generation and costs
    prompts 1.5 to 1.8 % ([strata.md](docs/strata.md)).
  - **"Verified" names its driver.** The whole procedure was verified with 615.71.09. With 620.73.04, which the
    procedure installs since 2026-12-11, three RTX 3090s ran the build, the trial load, the integrity test, the boot
    install and a reboot. The procedure in order from a fresh install, Turing cards and two-generation pairs have not
    run with 620.73.04 yet ([what ran at each pin](docs/results/README.md#what-ran-at-each-pin-of-the-fork)).
  - **What the data checks cover.** `which-setup.py --test` checks copies, not the reads and writes that programs on
    the cards make themselves. The copy modes of `tools/p2p_patterns` compare once, at the end of a run. The pages
    say so now, and `which-setup.py` no longer prints "the copy check passed" when one pair of three failed.
  - **Intel desktop CPUs.** The README and the setup page say that the patched driver refuses two cards in such a
    CPU's slots. `which-setup.py` does not know that rule yet; SETUP-WITH-AI.md tells the agent to check it.
- The setup page: driver 620 (it still said 615), RTX 50 as "works in a reader's report", llama.cpp's gains as P2P's
  own share, and a GTX 10 card or Tesla V100 beside an RTX 50 card no longer sent to VRAMShare (no driver runs both).
- SETUP-WITH-AI.md: three things `which-setup.py` does not know yet (no driver installed, Intel desktop CPUs, RTX
  3050 to 3070 Ti), and the temporary sudo rule is named when the agent stops early.
- Procedure step 11c and its troubleshooting entry show what `p2p-check.sh --pairs` prints at the pinned commit
  (`verified (on, GA102 + GA102: ...)`). Troubleshooting: Above 4G Decoding as a cause of `No space left on device`;
  geforce-bar1-resize's `uninstall.sh` as a cause of the `RMForceStaticBar1=0` refusal; the two boot installs in one
  build ran over a reboot; the slow NCCL start does not happen at every start on idle cards.
- [pascal-and-volta.md](docs/pascal-and-volta.md) has its own step that gets the repository.
- The llama.cpp copy (llama.cpp-vramshare) and the Strata fork are not updated any more: the pages that offer them
  say so.

## 2026-12-11

- Results: SeedVR2 with two more patches (the model loaded while the VAE encodes; the VAE's tiles shared with the
  other cards) on three RTX 3090s with P2P: 720p 44 → 31 s, 1080p 95 → 61 s from SeedVR2 as released
  ([setups](reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090.md)).
- Results: [SeedVR2 with a faster BlockSwap](reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090.md).
  A patch for SeedVR2 copies the next block in while the current one computes and drops the copy back: upscaling from
  the second card over P2P 18 % less, from system RAM half. With RAM to spare, RAM is then as fast as the second card.
- Results: [SeedVR2's video upscaling with P2P](reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090.md) on two RTX 3090s. With the model's
  blocks kept on the second card, the upscaling took 13-36 % less time than with them in system RAM; without P2P the
  second card was barely better than system RAM.
- Troubleshooting: [P2P copies at 1.7 GB/s where the slot carries 13](docs/troubleshooting.md#p2p-copies-at-17-gbs-where-the-slot-carries-13-a-card-that-sat-idle). A card
  with nothing to do drops its PCIe link to generation 1, and P2P copies into its memory do not wake it; holding its
  memory clock (`nvidia-smi -lmc`) for the job brings the full speed back.
- Route 2 of [mixing generations](docs/mixed-generations.md) installs `libegl1` with the Vulkan headers: NVIDIA's
  Vulkan driver needs it, and a machine without a desktop may lack it
  ([troubleshooting](docs/troubleshooting.md#vulkan-finds-no-nvidia-card-on-a-machine-with-no-desktop)).
- `tools/which-setup.py` judges "VRAMShare's option at every boot" by what the next boot loads (the `nvidia-drm` that
  modprobe resolves, and the option in modprobe's configuration), so the P2P guide's boot install with VRAMShare's
  change counts; before, it said "loaded by hand (gone after a reboot)" there. Run as a normal user it says that the
  option's value needs root to read, instead of "not loaded".
- **Driver 620.73.04.** Ubuntu's archive no longer has 615.71.09: `nvidia-driver-615-open` installs 620.73.04 through a
  transitional package, so a new install by the old steps got a user space the pinned build could not run with. The
  procedure now installs `nvidia-driver-620-open` and pins the fork at `cfcccdc`, its 620.73.04 version (a port by
  Rooster-Cogburn77). The [security review](docs/security-review.md#the-62073-04-version) covers it, compared file by
  file with the 615 review; procedure step 17 has [the way up from a 615.71.09 install](docs/procedure.md#from-61571-09-to-62073-04),
  done on three RTX 3090s. The toolkit note changes too: driver 620 supports CUDA 13.5. The two-generations route's
  `libcuda` script moves to aikitoria's 620 version (`1650e67`): it applies to 620.73.04, not yet run on a mixed pair.
  `tools/which-setup.py` names driver 620.
- `tools/which-setup.py --test --report` prints a report of the machine in the shape the results pages use (cards, board, software, each pair), and the issue form "Report your machine" asks for it.
- **A license**: this guide, its scripts and its test programs are under the MIT license ([LICENSE](LICENSE),
  [README](README.md#license)).
- `tools/which-setup.py` warns about a Tesla V100 (or another Volta card) behind the chipset beside other cards: it
  can freeze when another card reads its memory through VRAMShare's memory sharing (not through CUDA P2P). The same
  change as VRAMShare's copy of the script.
- `tools/which-setup.py --test` says what to do when a pair loses data: `NCCL_P2P_DISABLE=1` until it is fixed, the
  IOMMU in passthrough mode, both cards in CPU slots. The README names it under "`OK` is not proof".

## 2026-12-10

- **Two readers' reports**: four RTX 3090s behind a PEX88096 PCIe 4.0 switch on an X470
  ([issue 7](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/7)): P2P on all six pairs at
  26 GB/s each way, vLLM tensor parallel across four from 21 to 96 tokens per second (the switch and P2P arrived
  together; their shares are not separated)
  ([report](reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md)). An
  RTX 5070 Ti + RTX 5060 Ti on NVIDIA's own 620.85.02
  ([issue 8](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/8)): the first RTX 50 pair with
  its data checked; static BAR1 alone still lost every copy, `RMPcieP2PType=1` with `RMForceP2PType=1` made them right,
  and two different Blackwell chips need the chip shim
  ([report](reports/ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md),
  [troubleshooting](docs/troubleshooting.md#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data)).
- Troubleshooting for cards behind a PCIe switch: geforce-bar1-resize refusing every card (`is the boot VGA device`), a
  runtime-suspended switch port, one pair at half the speed of the others, the integrity test failing at the very end
  with the card gone. `docs/boards.md`: the PEX88096 switch.
- `tools/which-setup.py` names the chip shim, with its values, for two different chips of one generation (Turing, RTX
  50): CUDA refuses them even where the driver offers P2P.

## 2026-12-08

- **The NCCL fork's download moves to release `v2.32.7-vramshare.5`** (in the
  [procedure](docs/procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p) and in troubleshooting). Over P2P it is
  as fast as `.4`. It fixes 70 MB files that NCCL left in `/dev/shm` each time a program ended without closing NCCL,
  on the routes where a helper thread does the copies (CUDA's copy engines, VRAMShare's); with this guide's settings
  NCCL takes neither, so a P2P setup was not hit.
- **`tools/which-setup.py` names release `.5`** for a set of RTX 30 cards.

## 2026-12-04

- **RTX 30 cards: the faster NCCL is quicker still.** VRAMShare's NCCL fork, release `v2.32.7-vramshare.4`, adds
  small all-reduces with a quicker kernel of its own: against NVIDIA's NCCL with this guide's settings, 38-46 % faster
  on two RTX 3090s and 40-45 % on three; llama.cpp generated 5 % faster on two cards and 8 % faster on three, prompts
  level ([procedure](docs/procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p)). The download in the procedure
  and in troubleshooting moves to `.4`.
- **`.4` fixes wrong sums of release `.3`** when one two-card communicator is called from two CUDA streams that do not
  wait on each other (its own all-reduce ran outside NCCL's order). With `.3`, `NCCL_VRAMSHARE_ONESHOT=0` avoids it.
  It also fixes a file-descriptor leak of NVIDIA's NCCL when a buffer registration fails.
- **`tools/which-setup.py` names release `.4`** for a set of RTX 30 cards.

## 2026-12-03

- **RTX 30 cards: an NCCL that is faster over P2P.** VRAMShare's NCCL fork, release `v2.32.7-vramshare.3`, adds two
  cards' mid-sized all-reduces with a kernel of its own (22-37 % faster than NVIDIA's NCCL at 32-512 KiB), and sets the read
  setting by itself where every card is on an AMD CPU's lanes. On two RTX 3090s, against NVIDIA's NCCL with this
  guide's settings, llama.cpp generated 3 % faster and read prompts 2 % faster; vLLM with its own all-reduce on
  generated up to 5 % faster than as installed
  ([procedure](docs/procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p)). Other cards: NVIDIA's choices.
- **`tools/which-setup.py` names that fork first for a set of RTX 30 cards**; its `NCCL_P2P_READ_ENABLE=1` tip stays
  for stock NCCL, and for other cards or an Intel board it now says the tip was measured on RTX 3090s on an AMD board.

## 2026-12-02

- **vLLM: leave its own all-reduce on with two identical cards on CPU lanes.** On two RTX 3090s on an X570's CPU lanes
  it ran clean and made vLLM generate 26-37 % faster than with P2P off, where NCCL's P2P alone gave 5-13 %, and read
  prompts 12 % faster ([the report](benchmarks/vllm/README.md#two-rtx-3090s-on-an-x570-cpu-lanes-vllms-own-all-reduce-works),
  [benchmarks/vllm/batched.py](benchmarks/vllm/batched.py)). The [procedure](docs/procedure.md#vllm-and-its-own-all-reduce)
  now splits the advice by slots: `--disable-custom-all-reduce` stays for a card in a chipset slot or two different
  chips, where it reset the test rig.
- **Let your AI set it up.** [SETUP-WITH-AI.md](SETUP-WITH-AI.md) tells an AI agent (Claude Code, Codex and the like)
  how to set P2P up on your machine with this guide: it checks your cards first, shows you the plan and waits for your
  yes, stops for the BIOS and every reboot, and times your own model before and after. [The setup page](https://cinderella-man.github.io/how-to-enable-p2p-on-nvidia-gpus/) picks the
  setup from your cards and gives you the message to paste. `AGENTS.md` and `CLAUDE.md` send agents to the file.
- **Strata:** [docs/strata.md](docs/strata.md), my build of Strata's split engine (two pull requests not merged yet)
  with P2P: prompts about 15 % faster and generating about 2 % on three RTX 3090s, against Strata's main.

## 2026-12-01

- **NCCL slower in some starts than in others, explained**
  ([troubleshooting](docs/troubleshooting.md#nccl-slower-in-some-starts-than-in-others-the-cards-were-idle-when-it-started)).
  An NCCL started while GeForce cards were idle plans for their slots' lowest speed and runs calls of 2-128 KB up to
  2.4 times slower for the whole run, over P2P too; NVIDIA's NCCL 2.32.6 and 2.32.7 both do. vLLM and PyTorch can be
  hit, llama.cpp is not. VRAMShare's NCCL fork, release `v2.32.7-vramshare.2`, reads the slot's full speed and stands
  in for NVIDIA's NCCL over P2P: on three RTX 3090s llama.cpp and GPT training as fast, the smallest all-reduces
  20-25 % quicker ([three-cards.md](docs/three-cards.md#nccl-and-cards-that-were-idle-at-the-start-2026-12-01)).
- **These pages rewritten for a reader who knows their cards and little else.** Every page opens with what it gets
  you, who it is for and what you need first. New: [the glossary](docs/glossary.md), "What you get" and "Will it work
  with your cards?" at the top of the README, a section per machine in [compatibility.md](docs/compatibility.md), and
  one shape for every report in [docs/results](docs/results/README.md). Nothing was removed; every old link still
  lands.
- **The companion project's names say `vramshare`**:
  [Cinderella-Man/vramshare](https://github.com/Cinderella-Man/vramshare). Step 16c's option file is
  `/etc/modprobe.d/vramshare.conf`, and the NCCL fork's settings are `NCCL_VRAMSHARE_*`. **A setup made before this
  day keeps working:** GitHub forwards the earlier addresses, an existing `drmshare.conf` keeps working,
  `tools/which-setup.py` recognizes a boot install made under either name, and settings named `NCCL_DRMSHARE_*` are
  still read.
- **vLLM on a Tesla V100 beside a newer card, in one process, with volta-forever's `main`**
  ([pascal-and-volta.md](docs/pascal-and-volta.md)): volta-forever fixed on its `main` (since `c37caa2`) the bug I
  reported, [nbald/volta-forever#27](https://github.com/nbald/volta-forever/issues/27) (v0.1.6 broke cuBLAS on the
  newer card), so vLLM's own start runs every card through `vf`, with the NCCL given by `VF_AUDIT_MAP`. Tested at
  `2cd5e9b` on a V100 + RTX 3090 with stock NCCL through system RAM: the same answers as one process per card, prefill
  about 1 % faster, decode level; `vf vllm serve --tensor-parallel-size 2` too. `tools/vllm-volta` stays for the
  release v0.1.6; it says so, and so do `which-setup.py` and the which-setup picture.

## 2026-11-30

- **These pages reorganised by reader**: a short README, the procedure with its nine-line overview first, the setup
  pages, reference pages, and the measurements in [docs/results](docs/results/README.md). Every old link still lands:
  moved sections are listed at the end of the page they left, with their old anchors.
- **Fork pin `13533a2`** (scripts only): the verified cards are named by their device id, where every one was called
  "RTX 3080 20GB"; `p2p-install.sh` warns when installed 615 packages are not held (fork commit `2d07df9`). The driver
  code is `85929ec`'s.
- **P2P and VRAMShare at every boot, as one build and one install** ([procedure step 16c](docs/procedure.md#16c-vramshare-too-one-build-one-install)):
  on three RTX 3090s on an X570, the integrity test `ALL PASS`, the boot install and a reboot.
- **Step 17 verified for a new kernel**: a second installed kernel booted with the stock driver, then with the build
  after the rebuild; building for a kernel not yet booted (`KERNEL_UNAME`, `KVER`). A real kernel update through apt
  was not run.

## 2026-11-29

- **`NCCL_P2P_READ_ENABLE=1`** recommended with P2P when every card is on CPU lanes, and left off with a card behind a
  chipset.
- `tools/which-setup.py`, the which-setup picture, and `tools/vllm-volta` (vLLM with a Tesla V100 beside newer cards).
- VRAMShare's NCCL fork serves programs with one process per GPU too (PyTorch DDP, vLLM).
- Copy engines reading both ways reset the B550 test rig with VRAMShare as well
  ([troubleshooting](docs/troubleshooting.md#the-machine-resets-data-fabric-sync-flood)).

## 2026-11-28

- **"Offered" and "verified" instead of "OK"**: `OK` from the driver is not proof, and the README lists every case
  where it was wrong. Fork pin `9f80306`: `p2p-check.sh` without `--integrity` ends in
  `SETUP OK, DATA NOT CHECKED`.
- **Fork pin `4361112`**: cards on two root ports of an Intel desktop or laptop CPU are refused (fork commit `e067c4a`):
  such a CPU does not route peer reads. The GA102 cards with passing integrity tests are verified.
- **Fork pin `85929ec`** (scripts and the integrity test): a boot install that works on Debian's kernel versions,
  checks that the next boot loads it, and shows the values a failed transfer read. Run at this pin on three RTX 3090s,
  everything but the reboot.
- Step 4b run on a Zotac RTX 3080 12 GB and an RTX 4080 SUPER with Resizable BAR off.
- The guide points to my forks of noon-at-cgn's tools, `geforce-bar1-resize` included.

## 2026-11-25

- **Fork pin `b70b69c`**: peer access between all cards at once, for three or more cards; the scripts take only module
  files (fork commit `4c5a97a`). Three RTX 3090s, trial load.
- **Fork pin `d8f11e2`**: cards on two Intel CPU sockets of the Xeon E5/E7 generations up to v4 are refused, as in
  NVIDIA's own driver (fork commit `acd74cf`); the integrity test tells a slow pair from a hung one.
- **The VRAMShare pages moved to their own repository**, with their history. Stubs stay at the old paths.

## 2026-11-24

- **Fork pin `25c929e`**: an opt-in driver key, off unless set.
- Two generations, RTX 2060 + RTX 3060 ([mixed-generations.md](docs/mixed-generations.md)), verified on one pair.
- vLLM on the Turing pair ([benchmarks/vllm](benchmarks/vllm/README.md)).

## 2026-11-23

- **The procedure verified twice**: on the original test rig, then on a fresh Ubuntu 26.04.1 install by a reader with
  only this repository. That run found two gaps, both fixed: `git` was missing in step 6, and the initramfs needed
  step 16a.
- The guide clones the user's fork of geforce-dynbar1-p2p, with the fixes on its `main`.
- The RTX 3080 pair, the Turing pair, two Tesla V100s and two P106-090s; the benchmarks; the security review of the fork.

## 2026-11-22

- The first run on the test rig: driver, build, trial load and integrity test
  ([test-rig session](docs/results/test-rig-session.md)).
