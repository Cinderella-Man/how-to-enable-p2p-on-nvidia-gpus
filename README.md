<a id="how-to-enable-p2p-on-nvidia-geforce-gpus-ubuntu-2604"></a>
# How to enable P2P on NVIDIA GeForce GPUs (Linux: Ubuntu 26.04)

You have two or more GeForce cards and run one model across them. Today everything one card sends the other takes a
detour through system RAM, because NVIDIA's driver switches the direct route off for GeForce cards.

This guide switches it on: GPU-to-GPU peer-to-peer (P2P) over PCIe, on Ubuntu 26.04. With P2P, one card copies
straight into the other's memory instead of through system RAM. CUDA, NCCL, PyTorch and vLLM then use it with no
change. It was tested and works on two RTX 3090s and on two RTX 3080s. Turing cards and pairs of two generations work
too, and are marked experimental.

**Linux only.** The guide patches NVIDIA's Linux driver. There is no Windows version, and [WSL2](docs/glossary.md#linux-only-wsl2-dual-boot) does not help:
there Windows' own driver keeps the cards. On a Windows PC, install Ubuntu 26.04 beside Windows (dual boot; a second SSD is
the simplest) and run your models from Linux.

- **Two cards on an Intel Core CPU, cards of different generations such as a Tesla V100 beside an RTX 3090, or an
  NVIDIA card beside an AMD or Intel card?** See [VRAMShare](#when-p2p-is-not-possible-vramshare): those cards share
  video memory directly.
- **A word you do not know** (P2P, NCCL, BAR1, chipset slot)? [The glossary](docs/glossary.md) explains each in a
  sentence or two.
- **Let your AI set it up.** Pick your cards on [the setup page](https://cinderella-man.github.io/how-to-enable-p2p-on-nvidia-gpus/) and paste the message it gives you into
  Claude Code, Codex or a similar agent on the machine. It checks your cards first, shows you the plan, and stops for
  the BIOS and every reboot. *AI agents: clone this repository and follow [SETUP-WITH-AI.md](SETUP-WITH-AI.md) from
  the clone.*

<a id="what-p2p-changed-on-that-rig"></a>
## What you get

P2P pays off when one model is split across your cards and they exchange results after every layer: tensor split in
llama.cpp, tensor parallel in vLLM, training on several cards. How much you gain depends on the program, on how many
cards share the model and on the board. On the machines measured so far, two cards serving one chat gained between
nothing and 12 %. Three cards reading a prompt, or many chats at once, gained a quarter to a third.

llama.cpp with Qwen3.8-27B across three RTX 3090s, tokens per second for a 2048-token prompt / for generation,
measured in November 2026 with the llama.cpp of that time:

| Machine | llama.cpp built without NCCL | built with NCCL, through system RAM | built with NCCL, with P2P |
|---|---|---|---|
| A consumer X570 board, one card in a chipset slot (Q8_0) | 348 / 32.5 | 1,366 / 51.2 | **1,695 / 54.7** |
| A server board, every card in a x16 CPU slot (an outside report: Q4_K_M and a larger batch, `-ub 2048`; not repeated here) | 795 / 41.4 | 860 / 67.5 | **2,742 / 72.3** |

- **Against llama.cpp's default, layer split, the gain is in generation.** The table is tensor split (`-sm tensor`),
  where every card works on every layer. On the consumer board it generated at about 55 tokens/s against 28.5 with
  layer split. On the server board: 72.3 against 42.7, at the same prompt speed (2,742 against 2,711). Tensor split's
  prompts depend on a fast exchange between the cards: on that server board they fell to 860 without P2P. On the
  consumer board layer split's prompt speed was not measured.
- **Take the first step even if you never patch a driver: llama.cpp built with NCCL.** It runs on NVIDIA's stock
  driver, through system RAM. On the consumer board's three cards it read prompts about 4 times faster. The reason:
  without NCCL, llama.cpp has an all-reduce of its own for exactly two cards, and with three or more it moves the
  results with generic copies, one after another. So two cards gain much less from NCCL: 4 % on two RTX 3090s, 46 %
  on an RTX 3060 + GTX 1070 Ti. llama.cpp's own Linux downloads are built without NCCL;
  [ready-to-run downloads with NCCL](https://github.com/Cinderella-Man/patches/blob/main/ggml-org/llama.cpp/NCCL.md)
  need no build.
- **P2P adds to that.** On the consumer board: 24 % on prompts and 7 % on generation. On the server board of the
  outside report: 3.2 times on prompts. Why that machine gained so much more is not known. NCCL through system RAM
  gave it only 8 %, where it gave the consumer board about 4 times.
- **Two cards gain less than three.** Two RTX 3090s on CPU lanes read prompts at 1,729 tokens/s through system RAM
  and at 1,818 with P2P, 5 % more. Generation did not change. Two RTX 50 cards in an outside report gained 7 % on
  prompts.
- **vLLM on two RTX 3090s on CPU lanes: one chat 10 % faster, 32 or more chats at once 26 to 36 % faster**, and
  prompts 12 % faster. That is vLLM's own all-reduce, which it switches on by itself with P2P, against a start in
  which NCCL ran at its usual speed
  ([vLLM](benchmarks/vllm/README.md#two-rtx-3090s-on-an-x570-cpu-lanes-vllms-own-all-reduce-works)). On other
  machines vLLM ranged from slower to 32 % faster. On a pair of two different chips with one in a chipset slot vLLM's
  own all-reduce reset the machine; on an RTX 3060 + RTX 3090 in the same slots it ran, 17 % slower with 32 chats.
- **Some things do not get faster, and some get slower.** llama.cpp's layer split gains nothing: its cards hardly
  exchange anything. A card in a slow slot caps every route. Strata read prompts 9 to 10 % more slowly with NCCL over
  P2P than through system RAM ([Strata](docs/strata.md)).

The numbers for your kind of cards, and what others measured on their machines:
[llama.cpp](docs/llama-cpp.md), [results](docs/results/README.md), and every machine tried, mine and readers', one file
each: [reports](reports/README.md).

### What P2P changed on the test rig

The data exchange itself, measured with NVIDIA's own tools. On the test rig one card sits in a PCIe 3.0 x4 chipset
slot, which caps every route between the two cards. There P2P cut the start of a copy from 19 to 1.5 µs and raised
NCCL's all-reduce from 1.9 to 2.75 GB/s, with 0 errors in 1.5 TB of test copies. Two cards on PCIe 4.0 x8 CPU lanes
copied 13 GB/s. These are speeds of the data exchange, not of a whole workload: on the Turing pair vLLM generated 1 %
faster. Every number: [docs/results](docs/results/README.md) and [docs/benchmarks.md](docs/benchmarks.md).

<a id="which-path-is-yours"></a>
## Will it work with your cards?

| Your cards | P2P | Follow |
|---|---|---|
| RTX 3080, 3080 Ti, 3090, 3090 Ti | **verified** (RTX 3080 and RTX 3090 here; RTX 3080 Ti and RTX 3090 Ti in outside reports) | [the procedure](docs/procedure.md) |
| RTX 20 series, GTX 16 series | **works**, experimental; I ran it with driver 615.71.09, not yet with 620.73.04. With 620.73.04 one reader's six RTX 2080 Ti got P2P on all pairs, and a card [locked](docs/troubleshooting.md#a-card-locks-under-long-p2p-transfers-tlb-invalidation-failed-then-gpu-is-probably-locked) at large llama.cpp batches | [the procedure](docs/procedure.md), with its boxes marked *Turing* |
| An RTX 20 or GTX 16 card with an RTX 30 card | **works**, experimental; run with driver 615.71.09, not yet with 620.73.04 | [the procedure](docs/procedure.md), with its boxes marked *Two generations* |
| Three or more of the cards above | **works** | [the procedure](docs/procedure.md); what differs: [three cards](docs/three-cards.md) |
| GTX 10 series, P106 and P104 mining cards, Tesla V100, Tesla P40 | **verified** on two P106-090s and on two Tesla V100s, on NVIDIA's own driver 580, with no patch; Tesla P40s in an outside report; other models not run | [pascal-and-volta.md](docs/pascal-and-volta.md) |
| RTX 3050 to 3070 Ti, RTX 40 series | **works** on RTX 3060s in readers' reports (both of its chips, and the two mixed with the chip shim), and with an RTX 3090 on my test rig (with the chip shim, also at every boot); other models and RTX 40 not tested | [the procedure](docs/procedure.md), with its [opt-in for every boot](docs/procedure.md#cards-that-need-the-opt-in) |
| RTX 50 series | **works** in outside reports (two RTX 5090s; RTX 5070 Ti + RTX 5060 Ti); not tested here | [compatibility](docs/compatibility.md#which-path-in-detail) |
| A Tesla V100 or a GTX 10 card with a card of another generation | **not possible** with P2P | [VRAMShare](#when-p2p-is-not-possible-vramshare) |
| Any cards in two slots of an Intel Core CPU (desktop or laptop), two RTX 3090s too | **not possible** on any driver: the CPU passes writes between its slots, not reads | [intel.md](docs/intel.md): why, and what works instead |

Every setup tried so far, mine and readers', with its result: [docs/compatibility.md](docs/compatibility.md).

Whatever the cards, the **motherboard** decides whether the traffic gets through and how fast. Both cards in slots
wired to the CPU is best, except on an Intel desktop CPU (Core): it carries only writes between its slots, and the
patched driver refuses that pair ([intel.md](docs/intel.md)). One card in a chipset slot works, at that slot's speed. Two cards behind the same chipset
got nothing through on an Intel Z390 and an AMD B550 (on an AMD X570 they passed, in a reader's report), and cards
behind the switches of a mining board get nothing through. Check yours before you install anything:
[boards.md](docs/boards.md).

### Ask your machine

`tools/which-setup.py` looks at your cards and the slots they sit in. It tells you which setup fits each pair of cards
and lists the steps left. It changes nothing:

```bash
curl -fsSO https://raw.githubusercontent.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/v2026.12.20.2/tools/which-setup.py && python3 which-setup.py
```

### Which setup, as a picture

The same questions as a picture, for running and for training LLMs, with each setup's results at the bottom. The
first YES names the fastest setup: CUDA P2P where it is possible, VRAMShare and its NCCL fork where it is not, plain NCCL
through system RAM where neither works.

[![Running or training LLMs on two or more NVIDIA GPUs: which setup?](docs/assets/which-setup/which-setup.png)](docs/assets/which-setup/which-setup.png)

## What it takes

- **Linux: Ubuntu 26.04 with NVIDIA's driver 620.73.04, and a second machine to work from over SSH.** Not Windows,
  not WSL2. The procedure stops the
  desktop while the driver is swapped.
- **A patched kernel driver.** The guide replaces NVIDIA's open kernel modules with a patched build of the same
  version. `libcuda` and `nvidia-smi` stay Ubuntu's own packages. Read the [disclaimer](#disclaimer); what is in the
  patch was checked in the [security review](docs/security-review.md).
- **You try before you install.** The first load is a trial: nothing is installed, and a reboot returns to the stock
  driver. Only after the data check passes do you install it for every boot.
- **There is a way back.** The last step of the procedure returns the machine to the stock driver.

<a id="documents"></a><a id="the-procedure-in-short"></a><a id="llamacpp-build-it-with-nccl"></a><a id="more-speed-tensor-parallel-changes-in-a-llamacpp-copy-experimental"></a>
## Set it up

[docs/procedure.md](docs/procedure.md) takes you from a fresh Ubuntu 26.04 install to P2P working and your programs
using it, with a check after each step. [Its first section](docs/procedure.md#the-procedure-in-short) is the whole
procedure in nine lines. It covers RTX 30 cards, Turing cards, pairs of two generations and three or
more cards: where a step differs, a box marked for those cards says so. It ends with llama.cpp built with NCCL. On
three RTX 3090s that was the biggest single step: prompts went from about 350 to 1,370 tokens/s through system RAM,
and to 1,700 with P2P. Two cards gain far less from NCCL ([why](#what-you-get)).

Pascal (GTX 10, P106) and Volta (Tesla V100) cards run on NVIDIA's own driver 580, with no patch: follow
[pascal-and-volta.md](docs/pascal-and-volta.md) instead. If the script or the picture names VRAMShare, see
[below](#when-p2p-is-not-possible-vramshare).

## `OK` is not proof

`OK` from `nvidia-smi topo -p2p r` means only that the driver offers P2P for that pair. It does not mean that the data
arrives, nor that P2P is faster than system RAM. So far `OK` was wrong in eight cases, most of them without any error
([the list](docs/compatibility.md#ok-is-not-proof)). This guide says **offered** for `OK`, and **verified** only once
the data was checked.

What does prove it: the data, checked, as the integrity test does ([procedure step 14](docs/procedure.md#14-integrity-test),
`ALL PASS`), and a speed the link can carry. With another driver, [`tools/p2p_patterns.cu`](tools/p2p_patterns.cu)
checks the data with only `nvcc`. For NCCL, PyTorch and vLLM, also look at NCCL's `via` line: NCCL can still go
through system RAM ([troubleshooting](docs/troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).

**Does your machine lose data between its cards?** Workstation and Tesla cards have P2P with NVIDIA's stock driver,
and NCCL uses it wherever the driver offers it, so this matters without any patch too. One command checks every pair
the driver offers P2P for, on any driver: `python3 which-setup.py --test` copies 64 MiB each way and compares every
byte. A pair that loses data gets a `WRONG` line and what to do (a pair with no CUDA P2P that takes VRAMShare is
checked through VRAMShare when the script runs from a clone of VRAMShare). It checks copies. It does not check the reads and
writes that programs on the cards make themselves, which is how NCCL moves data: on two boards in
[the list](docs/compatibility.md#ok-is-not-proof) copies were right while reads were wrong. For those,
`tools/p2p_patterns` reads in each direction (`r01`, `r10`).

<a id="when-p2p-is-not-possible-hidden-gem"></a>

<a id="when-p2p-is-not-possible-drmshare"></a>
## When P2P is not possible: VRAMShare

Use P2P whenever your pair has a route above: it works for every CUDA program. Where no route exists or none fits, the
companion repository **[VRAMShare](https://github.com/Cinderella-Man/vramshare)** shares video memory between the cards
instead. On most pairs of two cards that was faster than NCCL through system RAM
([where it was not](https://github.com/Cinderella-Man/vramshare#where-it-was-not-faster)). It is one opt-in option in
`nvidia-drm` on NVIDIA's own driver 580, 595, 615 or 620: that one module is rebuilt, the rest of the driver and
`libcuda` stay as they are. VRAMShare is experimental. It is not P2P:
Vulkan programs use it directly, and CUDA programs through its NCCL fork, PyTorch and vLLM included.

VRAMShare is for:

- **a Tesla V100 or a Pascal card with a card of another generation.** These run only on NVIDIA's closed driver 580,
  and CUDA refuses peer access between two architectures.
- **two generations of Turing or newer on NVIDIA's stock driver.** This guide's routes for them need the patched
  driver, plus a patched copy of `libcuda` or root.
- **programs that use Vulkan rather than CUDA**, such as llama.cpp's Vulkan backend.
- **an NVIDIA card beside an AMD Radeon card.** CUDA P2P cannot exist between two vendors; VRAMShare shares memory
  between them ([its AMD page](https://github.com/Cinderella-Man/vramshare/blob/main/docs/amd.md)).
- **an NVIDIA card beside an Intel Arc card.** The same: VRAMShare shares memory between them on an AMD CPU
  ([its Arc page](https://github.com/Cinderella-Man/vramshare/blob/main/docs/arc.md)).
- **any cards on an Intel Core CPU** (desktop or laptop). It passes writes between its slots but not reads, so no
  driver gives P2P there. VRAMShare needs only the writes: on an RTX 3060 + RTX 3090 llama.cpp read prompts 11-13 %
  faster and NCCL ran 1.5 times as fast as through system RAM ([intel.md](docs/intel.md)).

VRAMShare does not get around the board: where the board drops peer traffic, nothing arrives either way. What VRAMShare
tested: [compatibility.md](docs/compatibility.md#when-p2p-is-not-possible-what-vramshare-tested). How its NCCL fork
compares with P2P: [results](docs/results/README.md#vramshares-nccl-fork-against-p2p).

## Status

- **Verified with driver 615.71.09:** the whole procedure on a fresh Ubuntu 26.04.1 install, followed in order by a
  reader with only this repository. The integrity test passed on both RTX 30 pairs, 1.4 TiB byte-exact. The boot
  install brought P2P back after every reboot.
- **With driver 620.73.04, which the procedure installs now:** three RTX 3090s ran the build, the trial load, the
  integrity test on all three pairs, the boot install and a reboot. The whole procedure from a fresh install has not
  been repeated with 620.73.04.
- **Experimental:** Turing cards, and pairs of two generations. I ran both with 615.71.09 and neither with
  620.73.04 yet. One reader ran six RTX 2080 Ti with 620.73.04: P2P on all pairs, and a card locked at large
  llama.cpp batches ([the report](reports/xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064.md)).
- **Every setup and outside report**, with its result: [compatibility.md](docs/compatibility.md#status).

## More documentation

- **Before you start**: [will it work with my cards](docs/compatibility.md) (every setup tried, outside reports
  included), [will it work on my board](docs/boards.md), [the words used here](docs/glossary.md),
  [the security review](docs/security-review.md).
- **At the machine**: [the procedure](docs/procedure.md). Background and results for your kind of cards:
  [Turing](docs/turing.md), [two generations](docs/mixed-generations.md), [three or more cards](docs/three-cards.md),
  [Pascal and Volta](docs/pascal-and-volta.md), [llama.cpp](docs/llama-cpp.md), [Strata](docs/strata.md).
- **When something goes wrong**: [troubleshooting](docs/troubleshooting.md), by what you see on the screen.
- **Machines like yours**: [reports](reports/README.md) (every machine tried, one file each), [results](docs/results/README.md),
  [benchmarks](docs/benchmarks.md), [vLLM](benchmarks/vllm/README.md), the [tools](tools/README.md).
- **For the curious**: [how the patched driver works](docs/how-it-works.md), [what changed when](CHANGELOG.md).

## How it works, in short

You do not need this to use it. NVIDIA's stock GeForce driver offers no peer access: `nvidia-smi topo -p2p r` says
`GNS`, and `cudaDeviceCanAccessPeer` returns 0. The guide swaps NVIDIA's open kernel modules for a patched build of
the same version, 620.73.04:
[Cinderella-Man/geforce-dynbar1-p2p](https://github.com/Cinderella-Man/geforce-dynbar1-p2p). That is a fork of
[noon-at-cgn/geforce-dynbar1-p2p](https://github.com/noon-at-cgn/geforce-dynbar1-p2p) with the fixes Ubuntu 26.04
and Linux 7.0 needed, and the fixes made since ([each one](docs/how-it-works.md#what-the-fork-changes-compared-to-upstream)).
The user-space driver (`libcuda`, `nvidia-smi`) stays Ubuntu's own package.

It uses Ubuntu 26.04's packaged NVIDIA driver 620 and CUDA 13.5. It was tested on two RTX 3090s, two RTX 3080s, an RTX
2060 + GTX 1650 SUPER (Turing) and an RTX 2060 + RTX 3060 (two generations) with the earlier driver 615, and on three
RTX 3090s with 620. Pascal and Volta cards get P2P from
NVIDIA's own driver 580.

## Problems and reports

**Tell me how it went on your cards and your board, working or not.** Every report gets a file in
[reports/](reports/README.md) and a row in [the list of setups](docs/compatibility.md#status), and a failure saves the next owner of the same board an evening.
What to gather, and the command for each: [reports/TEMPLATE.md](reports/TEMPLATE.md). Include the output of
`python3 tools/which-setup.py --test --report`: it ends with a report of your machine in that shape, with a file
name.

CUDA P2P, the patched driver and the patched copy of `libcuda`:
[this repository's issues](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues). VRAMShare, its
NCCL fork and the llama.cpp copy: [VRAMShare's issues](https://github.com/Cinderella-Man/vramshare/issues).

## Disclaimer

This loads an **experimental, patched kernel driver**. It can hang the machine or corrupt GPU memory. The upstream
project has verified it only on RTX 3080 20GB pairs; other GA102 cards are "on by default, untested" there, and Turing
cards are opt-in. Use at your own risk, run the integrity test on your own pair, and keep a way back to stock
(`p2p-fallback.sh`).

## Credits

- [noon-at-cgn/geforce-dynbar1-p2p](https://github.com/noon-at-cgn/geforce-dynbar1-p2p): the patched driver and its
  scripts, which [the fork](https://github.com/Cinderella-Man/geforce-dynbar1-p2p) builds on. It in
  turn builds on the P2P work of tinygrad, aikitoria, Duanyll and dingiv (see its README).
- [noon-at-cgn/geforce-bar1-resize](https://github.com/noon-at-cgn/geforce-bar1-resize): enlarges the Turing cards'
  memory window at every boot ([docs/turing.md](docs/turing.md)); this guide uses [the fork](https://github.com/Cinderella-Man/geforce-bar1-resize), which carries
  fixes since.
- [aikitoria/open-gpu-kernel-modules](https://github.com/aikitoria/open-gpu-kernel-modules): the `libcuda` patch
  script that lets CUDA pair two GPU generations ([docs/mixed-generations.md](docs/mixed-generations.md)).
- Christian König and the [amdgpu](https://sources.debian.org/src/linux/6.19.6-2/drivers/gpu/drm/amd/amdgpu/amdgpu_dma_buf.c)
  developers: the dma-buf technique behind [vramshare](https://github.com/Cinderella-Man/vramshare), whose own credits name the llama.cpp work it builds on.
- [cmp50hx-unlock](https://github.com/xrip/cmp50hx-unlock): the earlier same-chip Turing P2P report (TU102), with a
  different route to large windows.
- [Ubsefor](https://github.com/Ubsefor/open-gpu-kernel-modules/commit/0e23c574b430c27d7b5ae394bc6ca488aff346cd): the
  CXL build fix for Linux 7.0.
- [NVIDIA open-gpu-kernel-modules](https://github.com/NVIDIA/open-gpu-kernel-modules): the driver, dual MIT/GPLv2.

## License

This guide, its scripts and its test programs are free to use, change and share under the [MIT license](LICENSE).

The patched driver is a separate repository with its own license. So are the projects linked under `tools/`: NVIDIA's
samples, tests and NCCL, and the repository with the `libcuda` patch script.
