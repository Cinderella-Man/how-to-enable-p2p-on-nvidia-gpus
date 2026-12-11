# Changelog

- **What you get:** what changed when, newest first: the procedure, the fork it pins
  ([Cinderella-Man/geforce-dynbar1-p2p](https://github.com/Cinderella-Man/geforce-dynbar1-p2p)) and these pages.
- **Who it is for:** you set P2P up a while ago and want to know what is new, or you want the date of a change.
- **How to use it:** the guides describe the current state only; the dates live here. Each pin's full story, with
  what ran at it: [results](docs/results/README.md#status-of-each-step) and the
  [security review](docs/security-review.md).

## 2026-12-11

- Results: SeedVR2 with two more patches (the model loaded while the VAE encodes; the VAE's tiles shared with the
  other cards) on three RTX 3090s with P2P: 720p 44 → 31 s, 1080p 95 → 61 s from SeedVR2 as released
  ([setups](docs/results/setups.md#two-rtx-3090s-seedvr2-video-upscaling-with-its-blocks-on-the-second-card-works)).
- Results: [SeedVR2 with a faster BlockSwap](docs/results/setups.md#two-rtx-3090s-seedvr2-video-upscaling-with-its-blocks-on-the-second-card-works).
  A patch for SeedVR2 copies the next block in while the current one computes and drops the copy back: upscaling from
  the second card over P2P 18 % less, from system RAM half. With RAM to spare, RAM is then as fast as the second card.
- Results: [SeedVR2's video upscaling with P2P](docs/results/setups.md#two-rtx-3090s-seedvr2-video-upscaling-with-its-blocks-on-the-second-card-works) on two RTX 3090s. With the model's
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
  ([report](docs/results/outside-reports.md#outside-report-four-rtx-3090s-behind-a-pex88096-switch-on-an-x470)). An
  RTX 5070 Ti + RTX 5060 Ti on NVIDIA's own 620.85.02
  ([issue 8](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/8)): the first RTX 50 pair with
  its data checked; static BAR1 alone still lost every copy, `RMPcieP2PType=1` with `RMForceP2PType=1` made them right,
  and two different Blackwell chips need the chip shim
  ([report](docs/results/outside-reports.md#outside-report-rtx-5070-ti--rtx-5060-ti-16-gb-on-an-asus-b850),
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
- **Strata:** [docs/strata.md](docs/strata.md), our build of Strata's split engine (two pull requests not merged yet)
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
  ([pascal-and-volta.md](docs/pascal-and-volta.md)): volta-forever fixed on its `main` (since `c37caa2`) the bug we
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
- The guide points to our forks of noon-at-cgn's tools, `geforce-bar1-resize` included.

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
