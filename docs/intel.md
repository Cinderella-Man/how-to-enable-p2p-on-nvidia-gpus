# Two cards on an Intel desktop CPU: no P2P, and what works instead

- **What you get:** the answer before you spend an evening on it. Between two cards in the slots of an Intel Core CPU,
  CUDA P2P is impossible on any driver, whatever the cards, two identical RTX 3090s too. This page shows why, what you
  would see if you tried, and what does work there: on an RTX 3060 + RTX 3090 the cards writing into each other made
  llama.cpp 11-13 % faster on prompts and NCCL 1.5 times as fast as through system RAM.
- **Who it is for:** you have two or more NVIDIA cards in a PC with an Intel Core desktop or laptop CPU (Core i3, i5,
  i7, i9 or Core Ultra). Not for Intel Xeon workstation and server boards, cards joined by an NVLink bridge, or cards
  below one PCIe switch ([below](#who-this-is-not-for)).
- **What you need first:** nothing. Read this before you install the patched driver. If it is already installed, it
  does no harm: it refuses such a pair by itself ([below](#if-you-already-installed-the-patched-driver)).

## Why there is no P2P on these CPUs

A card in a slot wired to the CPU reaches the other card through the CPU. Intel's desktop and laptop CPUs pass a
card's **writes** into the other card's memory, but not its **reads** of it. NVIDIA says so for Intel's client CPUs
([NVIDIA/open-gpu-kernel-modules#1253](https://github.com/NVIDIA/open-gpu-kernel-modules/issues/1253)).

Measured on a reader's Core i9-10900KF, with an RTX 3060 and an RTX 3090 in its two CPU slots
([issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10)):

- **Writes cross:** each card wrote into the other at 6.6 GB/s, every word right, both ways.
- **Reads do not:** every word read from the other card came back as `0xffffffff`. No error appeared anywhere: not in
  the program, not in the kernel log.

CUDA's [peer access](glossary.md#p2p-peer-to-peer-peer-access), the "P2P" of this guide, needs reads and writes. So:

- **The patched driver refuses the pair.** `nvidia-smi topo -p2p r` shows `TNS` between the cards, by design: the
  driver knows these CPUs and offers no P2P that would return wrong data.
- **Forcing writes on does not help.** With the patched driver loaded with `NVreg_RegistryDwords=ForceP2P=0x10`
  (writes allowed, reads not), `nvidia-smi topo -p2p w` said `OK`, but CUDA still refused peer access to every
  program and NCCL went through system RAM. CUDA has no P2P with writes only.
- **Forcing reads on too gives wrong data with no error.** An outside report on a Core i7-11700K had the driver force
  reads on: copies arrived right, but every read a program made of the other card's memory came back wrong. Never do
  it on these CPUs ([below](#do-not-force-it)).

The cards do not matter: the limit is in the CPU.

### Which CPUs

Intel Core desktop and laptop CPUs from the 2nd generation (Sandy Bridge, 2011) on: Core i3, i5, i7 and i9 up to the
14th generation, and Core Ultra. The Xeon E3, Xeon E and Xeon W-1x00 are built on the same chips and count too. The
Core X-series for X299 boards (Core i7-7800X to i9-10980XE) does not: it is built on Intel's server chips. The patched
driver and `tools/which-setup.py` recognise the CPUs by themselves.

Measured: the 10th-generation Core i9-10900KF above, and an 11th-generation Core i7-11700K in an outside report. For
the other generations it rests on NVIDIA's statement, which covers Intel's client CPUs as a whole.

### Who this is not for

- **Intel Xeon workstation and server boards** (X79, X99, Xeon W-2000/3000, Xeon Scalable): their CPUs pass reads
  between slots, and P2P can work there. Four RTX 2080 Ti on an X79 board with a Xeon E5 had it
  ([compatibility](compatibility.md#four-rtx-2080-ti-on-an-intel-x79-board)). Two CPU sockets are a case of their own
  ([boards.md](boards.md)).
- **Cards joined by an NVLink bridge** (two RTX 3090s, two RTX 2080 Ti, workstation cards): P2P goes over the bridge,
  not through the CPU. Not tested here.
- **Both cards below one PCIe switch** (a switch card in one CPU slot): the traffic stays inside the switch, and the
  patched driver does not refuse such a pair. Not tried on an Intel desktop CPU yet.

### A card behind the chipset

A chipset slot goes through a second chip on the board instead of straight to the CPU
([glossary](glossary.md#cpu-slot-cpu-lanes-chipset-slot)). Reports from Intel boards differ:

- **One card in a CPU slot, one behind the chipset:** on a B460 board with an i5-10400 (outside report) every read came
  back as `0xffffffff` and writes worked, as between two CPU slots
  ([troubleshooting](troubleshooting.md#peer-reads-return-0xffffffff-writes-work)). On a Z390 board three RTX A2000
  cards had P2P between the CPU-slot card and each chipset card, on NVIDIA's own driver
  ([compatibility](compatibility.md#three-rtx-a2000-12gb-on-an-intel-z390)).
- **Two cards behind the same chipset:** nothing arrived at all on an Intel Z390, nor on an AMD B550 (an AMD X570
  passed, in a reader's report). Keep at most one card there ([boards.md](boards.md)).

## Do not force it

Each of these makes a card read the other's memory. On these CPUs every such read returns `0xffffffff`, silently: the
model then computes with wrong numbers and nothing says so.

| Setting | What happens on these CPUs |
|---|---|
| `NVreg_RegistryDwords=ForceP2P=...` with reads on | forces CUDA P2P past the driver's refusal. Programs that read the other card get wrong data |
| `NCCL_P2P_READ_ENABLE=1` | NCCL reads across where P2P is on: wrong results |
| `NCCL_P2P_LEVEL=SYS` with P2P forced on | lets NCCL use that forced P2P |

Only the driver's own refusal (`TNS`) is safe here. The integrity test (`p2p-check.sh --integrity`) would catch the
wrong reads, but there is nothing to fix afterwards: it is the CPU.

## If you already installed the patched driver

It does no harm. It keeps refusing such a pair (`TNS`), the cards and the desktop work as before, and every program
goes through system RAM as with NVIDIA's own driver. To go back to Ubuntu's driver anyway:
[procedure step 18](procedure.md#18-back-to-stock). The route below works with the patched driver too.

## What works instead

| What | What it gives on these CPUs |
|---|---|
| **VRAMShare** (below) | the cards write into each other's memory: NCCL 1.5x, llama.cpp's tensor split 7-13 % faster on prompts, PyTorch training 6.5 %, measured |
| **llama.cpp's default split** (`-sm layer`) | needs no P2P: each card runs its own layers, and only a little data crosses. On the RTX 3060 + RTX 3090 it read 8K-token prompts fastest of all, and was fastest at everything on a mixture-of-experts model |
| **An NVLink bridge** | real P2P over the bridge, for cards that have the connector (RTX 3090, RTX 2080 Ti, workstation cards). Not tested here |
| **A PCIe switch card** with both cards below it | should give P2P, as the traffic stays in the switch. Not tried on an Intel desktop CPU yet |
| **Another CPU**: AMD Ryzen, Threadripper or EPYC, or an Intel Xeon workstation board | These pass reads between their slots, so P2P becomes possible, still with this guide's patched driver, and only for a pair the driver can pair: two cards on the same chip (two RTX 3090s), or two different chips of one generation with the [chip shim](procedure.md#t5-cuda-and-the-integrity-test) (an RTX 3060 + RTX 3090 on a Ryzen 9 3900X: [verified](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)). An RTX 20 + RTX 30 pair is experimental; a Tesla V100 or GTX 10 card with another generation gets no P2P on any CPU. Look your pair up in [compatibility](compatibility.md) before buying, and plan both cards on CPU lanes: with one behind the chipset, llama.cpp gained 3-4 % |
| **Nothing** | NCCL goes through system RAM, as it does now. Every program works, at that speed |

### VRAMShare: the cards write into each other's memory

[VRAMShare](https://github.com/Cinderella-Man/vramshare), the companion project, shares video memory between NVIDIA,
AMD and Intel cards: cards of different generations, an NVIDIA card with an AMD Radeon or an Intel Arc, and any two
cards on an Intel Core CPU. It needs only the writes, so it works on these CPUs. CUDA programs use it through its NCCL
fork, a drop-in `libnccl.so.2`: llama.cpp's tensor split, PyTorch and vLLM.

Measured on the reader's Core i9-10900KF with an RTX 3060 12 GB and an RTX 3090 24 GB, each in a CPU slot at PCIe 3.0
x8, against NVIDIA's own NCCL, which goes through system RAM there:

| Your program | NVIDIA's NCCL | With VRAMShare |
|---|---|---|
| llama.cpp, tensor split, Qwen3.8-27B Q4_K_M (a dense model): reading a prompt | 1,025-1,060 tokens/s | 1,140-1,190 tokens/s: **+11-13 %** |
| the same: generating | 38.6 tokens/s | 40.0 tokens/s: +3.4 % |
| llama.cpp, tensor split, Qwen4-35B-A3B (a mixture of experts): reading a prompt | 2,510-3,015 tokens/s | **+7 %** |
| the same: generating | 92.8 tokens/s | 97.4 tokens/s: +5 % |
| PyTorch, training a GPT model of 350M parameters (DDP) | 7,311 tokens/s | 7,784 tokens/s: **+6.5 %** |
| NCCL's exchange between the cards (all-reduce), 8 MiB and up | 4.0 GB/s | 6.0 GB/s: **1.5x** |

Every result was checked: 0 wrong. A 20-minute stress run was clean. Strata's split engine gained nothing there: it
streams most of a large model from system RAM in every prompt, through the same slots.

What it needs, in short: VRAMShare's change in `nvidia-drm` (one module of NVIDIA's driver, rebuilt; it can go into the
patched driver's build too), and its NCCL fork's release `.6` or newer, a download that knows these CPUs. Older
releases send such a pair through system RAM. The steps, with a check after each, are VRAMShare's own page for these
machines: [docs/intel.md](https://github.com/Cinderella-Man/vramshare/blob/main/docs/intel.md).

## Not tested yet

- Intel Core generations other than the 10th and 11th. Laptops.
- Three or more cards on such a CPU.
- Cards below one PCIe switch, or joined by NVLink, on such a CPU.

A report from your machine is welcome, whatever the result:
[the issues](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues).
