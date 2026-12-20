<a id="pascal-gtx-10-p106-and-volta-v100-cards"></a>
# GTX 10, P106, Tesla P40 and Tesla V100 cards (Pascal and Volta): P2P on NVIDIA's own driver 580

- **What you get:** two GTX 10, P106, Tesla P40 or Tesla V100 cards send data straight to each other instead of
  through system RAM. That is [P2P](glossary.md#p2p-peer-to-peer-peer-access), here on NVIDIA's own driver 580 with no
  patch. In [an outside report](../reports/2x-xeon_x99_4x-tesla-p40.md) two
  Tesla P40s then generated 21.6 tokens/s in llama.cpp against 20.8, and [NCCL](glossary.md#nccl), NVIDIA's library
  for moving data between cards, added another 6-9 % in generation and 14-23 % on prompts. Layer split gained
  nothing. On my own pairs, copies in both directions at once got 36 to 37 % faster; one direction alone stays at
  the slower slot's limit.
- **Who it is for:** owners of two or more cards of one older [generation](glossary.md#card-generations): GTX 10
  series, P106 and P104 mining cards and Tesla P40 (Pascal), or Tesla V100 (Volta). Tested: Tesla V100, P106-090, and
  Tesla P40 in the outside report ([the list](#machines-tried-so-far)). With RTX 20 or newer cards, go to
  [procedure.md](procedure.md). With one of these cards beside a card of another generation, P2P is not possible:
  use VRAMShare instead ([below](#what-works-on-these-cards)).
- **What you need first:** a board that routes traffic between its slots: cards behind a mining board's switches got
  nothing through. Everything else is in [Set it up](#set-it-up) on this page: driver 580, CUDA 12, the
  [IOMMU](glossary.md#iommu-passthrough-iommupt) in passthrough mode, and a test that checks every byte.

Also on this page: [vLLM on a Tesla V100](#vllm-on-a-tesla-v100), alone or beside a newer card, and PyTorch on GTX 10
cards.

## What works on these cards

Pascal and Volta cards run on NVIDIA's **closed** driver, and its **580** branch is the last that supports them. CUDA
13 dropped both, so programs for them are built with CUDA 12. The patched driver in this guide cannot run these
cards: it is built on NVIDIA's [open kernel modules](glossary.md#closed-driver-open-kernel-modules), which need the
GSP, a processor on the card that came with Turing. On the test rig the open driver rejected a GTX 1070 Ti with
`not supported by open nvidia.ko because it does not include the required GPU System Processor (GSP)`.

Everything here uses that [stock](glossary.md#stock-driver-patched-driver) 580 driver, unpatched. The P2P tests were
done on 2026-11-23; the vLLM sections further down carry their own dates:

| | Volta: 2x Tesla V100 PCIe 32 GB | Pascal: 2x P106-090 |
|---|---|---|
| P2P | **works** with the stock driver, once the IOMMU is in passthrough mode. Without that, data is silently lost | **works** with the stock driver, no override, in the test rig (B550). A mining board could not carry the traffic |
| Integrity test | passed: 264 cases, 1403.6 GiB byte-exact | passed in the test rig: 264 cases, 1403.6 GiB byte-exact. Failed on the mining board's first copy (hardware) |
| CUDA, PyTorch | CUDA 12.9 (on Ubuntu 26.04 with two changes: [troubleshooting](troubleshooting.md#cuda-12-on-ubuntu-2604-unsupported-gnu-version-or-exception-specification-is-incompatible)) | CUDA 12.4 and PyTorch 2.14.1 (CUDA 12.6 build) verified on a GTX 1070 Ti |
| vLLM | not in vLLM's own builds (no Volta code since its CUDA 13 builds, and its CUDA 12.9 builds left Volta out too); runs through [volta-forever](https://github.com/nbald/volta-forever), below | none: no vLLM build has Pascal code, and volta-forever is for Volta only |

Both need the IOMMU in passthrough mode and a motherboard that routes traffic between its slots. An outside report
found the same on Intel: four Tesla P40s on a dual-socket X99 board, where every peer copy came back wrong until
`iommu=pt`, and P2P works only between two cards on the same [socket](glossary.md#root-port-host-bridge-socket)
([the report](../reports/2x-xeon_x99_4x-tesla-p40.md)).

**A Pascal or Volta card with a card of another generation gets no P2P:** CUDA refuses peer access between two
architectures, and this guide's patched driver cannot run Pascal or Volta. For that pair use
[memory sharing](glossary.md#memory-sharing-vramshare) with
[VRAMShare](https://github.com/Cinderella-Man/vramshare/blob/main/docs/volta-dmabuf.md) instead: not P2P, but Vulkan
programs and NCCL programs (llama.cpp, PyTorch DDP, through its
[NCCL fork](https://github.com/Cinderella-Man/vramshare/blob/main/docs/nccl.md); vLLM on the Volta card only, through
volta-forever) can use it, on the same stock driver 580.
Tested with a Tesla V100 next to an RTX 3090, an RTX 2060 and a GTX 1070 Ti
([when to use it](../README.md#when-p2p-is-not-possible-vramshare)).

### Machines tried so far

| Cards | Board or slots | Outcome | Report |
|---|---|---|---|
| Two Tesla V100 PCIe 32 GB | B450 board: one [chipset slot](glossary.md#cpu-slot-cpu-lanes-chipset-slot) at [PCIe 2.0 x4](glossary.md#pcie-slot-lanes-x4-x8-x16), one CPU slot | works with the IOMMU in passthrough mode; before that, data was lost without an error | [below](../reports/ryzen7-5700x_asus-tuf-gaming-b450-plus-ii_tesla-v100-32gb_tesla-v100-32gb-chipset.md) |
| Two P106-090 mining cards | the test rig's B550 board: chipset slot and CPU slot | works, nothing forced | [below](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_p106-090_p106-090-chipset.md) |
| Nine P106-090 mining cards | mining board with PCIe switches | does not work: the driver said yes, the board dropped the first copy | [below](../reports/celeron-3865u_sunrise-point-lp_8x-p106-090-asm1184e_p106-090-chipset.md) |
| Four Tesla P40 | dual-socket Intel X99 board | works between two cards on the same socket, once `iommu=pt` is set | [outside report](../reports/2x-xeon_x99_4x-tesla-p40.md) |
| Tesla V100 + RTX 3090 | both at PCIe 3.0 x4 | no P2P (two generations); vLLM runs across both through system RAM | [vLLM on a Tesla V100](#vllm-on-a-tesla-v100) |

## Set it up

<a id="pascal"></a><a id="the-software-path-on-ubuntu-2604-verified"></a>
### 1. Driver 580 and CUDA 12

This puts the cards on the last [driver branch](glossary.md#driver-580-595-615) that runs them, with a CUDA that
still builds for them. The software path below was verified on Ubuntu 26.04. Tested on the test rig with a GTX 1070
Ti (GP104, CPU slot) next to an RTX 2060 (chipset slot):

| Layer | What works | Notes |
|---|---|---|
| Driver | `nvidia-driver-580` 580.178.04 from the Ubuntu archive (the closed one, not `-open`) | DKMS built it for kernel 7.0 in 2.5 minutes. Ubuntu also ships prebuilt modules (`linux-modules-nvidia-580-generic`) |
| CUDA | Ubuntu's `nvidia-cuda-toolkit`, CUDA 12.4.1 | NVIDIA's own repository for 26.04 only has CUDA 13, which cannot build for Pascal. Ubuntu's package brings GCC 13 along: 73 packages, about 2 GB to download |
| Test programs | this repository's `tools/` and `p2pBandwidthLatencyTest`, built with `/usr/bin/nvcc -arch=native` | |
| PyTorch | 2.14.1, CUDA 12.6 build (`--index-url https://download.pytorch.org/whl/cu126`) | Its architecture list includes `sm_60`, which runs on every Pascal card. The CUDA 13 builds do not |

Install the driver with `sudo apt install nvidia-driver-580` and hold its packages. Coming from this guide's patched-driver
setup (driver 620, or 615 on an earlier install): unhold and remove every package of that driver first (`apt-mark
unhold`, `apt purge`). Take CUDA from Ubuntu's
`nvidia-cuda-toolkit` package: NVIDIA's own repository for 26.04 has no CUDA 12.

The V100 machine below ran the same driver package on Ubuntu 24.04.5, with CUDA 12.9.

<a id="the-fix-iommu-passthrough"></a>
### 2. IOMMU in passthrough mode

Without this step P2P can look as if it works while the data is lost, with no error
([what happened on the V100 pair](../reports/ryzen7-5700x_asus-tuf-gaming-b450-plus-ii_tesla-v100-32gb_tesla-v100-32gb-chipset.md)). The IOMMU is the part of the CPU that
checks which device may touch which memory. The kernel option `iommu=pt` lets traffic between two cards pass:

```bash
printf 'GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT iommu=pt"\n' | sudo tee /etc/default/grub.d/99-p2p-iommu-pt.cfg
sudo update-grub && sudo reboot
```

On Intel use `intel_iommu=on iommu=pt`, as in [procedure.md step 4](procedure.md#4-iommu-in-passthrough-mode). After the
reboot every IOMMU group must be `identity`:

```bash
cat /sys/kernel/iommu_groups/*/type | sort | uniq -c
```

Undo: delete the file and run `sudo update-grub`.

<a id="p2p-what-the-stock-driver-says"></a>
### 3. See what the driver offers

This tells you whether NVIDIA's driver offers P2P for your pair. Run `nvidia-smi topo -p2p r` and read the
[answer](glossary.md#ok-gns-cns-tns-ns) for the pair:

- **`OK`: P2P is offered.** Two Tesla V100s showed it out of the box.
  **It does not block Pascal GPUs** either: two P106-090s got P2P in the test rig without any override
  ([below](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_p106-090_p106-090-chipset.md)). On the test rig the driver's P2P capability answer
  for a GTX 1070 Ti with itself was `0x67`: writes, reads, PCIe and loopback supported. `OK` is
  [not proof yet](glossary.md#offered-and-verified): step 4 checks the data.
- **`CNS`: the driver does not trust the board.** On the mining box
  ([below](../reports/celeron-3865u_sunrise-point-lp_8x-p106-090-asm1184e_p106-090-chipset.md)),
  `nvidia-smi topo -p2p r` said `CNS` (chipset not supported) for every pair, not `GNS` (GPU not supported).
  [`ForceP2P`](glossary.md#forcep2p) (below) overrides that check, and on that board the data still did not arrive.
- **It refuses Pascal + Turing pairs** (`NS`, capability `0x0800`, none of the read, write or PCIe bits). That refusal
  comes from the kernel driver itself, so the preload [shim](glossary.md#the-shim-the-patched-copy-of-libcuda) from
  [turing.md](turing.md) cannot help, and the closed driver cannot be patched. Different generations should not
  share memory this way anyway.
- **Two different Pascal chips** (for example GP104 + GP106) were not tested. The driver refuses different chips unless
  `ForceP2P` (below) is set, and CUDA would then still need the shim, as on Turing.

### `ForceP2P`: overriding the chipset check

Only for a pair the driver refuses in step 3: `CNS`, or two different Pascal chips. `ForceP2P` makes the driver
offer P2P on a board it does not trust. It does not make the board carry the traffic. NVIDIA marks it as a test
switch ("only be used to test on internal issues"): it removes the driver's safety check, so only the integrity test
tells whether the hardware actually carries the traffic.

```bash
echo 'options nvidia NVreg_RegistryDwords="ForceP2P=0x11"' | sudo tee /etc/modprobe.d/zz-p2p-test.conf
sudo update-initramfs -u
sudo reboot
```

Check: `grep RegistryDwords /proc/driver/nvidia/params` shows `ForceP2P=0x11`, and `nvidia-smi topo -p2p r` shows `OK`.
The IOMMU must be in passthrough mode as well ([above](#the-fix-iommu-passthrough)). Undo: delete the file, run
`sudo update-initramfs -u`, reboot.

How it works: the driver reads a registry key `ForceP2P`
([`nvrm_registry.h`](https://github.com/NVIDIA/open-gpu-kernel-modules/blob/580.178.04/src/nvidia/interface/nvrm_registry.h)).
Its PCIe P2P check returns "supported" at once when it is set, before the chipset table, the topology checks and the
same-chip check ([`p2p_caps.c`](https://github.com/NVIDIA/open-gpu-kernel-modules/blob/580.178.04/src/nvidia/src/kernel/platform/p2p/p2p_caps.c),
`_kp2pCapsCheckStatusOverridesForPcie`). `0x11` allows reads and writes.

<a id="building-the-test-programs-for-pascal-and-volta"></a>
### 4. Build the test programs and run the integrity test

This is the proof. The [integrity test](glossary.md#integrity-test) copies between the two cards in both directions
and at many sizes, and compares every byte.

Use CUDA 12 (`/usr/bin/nvcc` from Ubuntu's `nvidia-cuda-toolkit`, or `/usr/local/cuda-12.x/bin/nvcc`). `-arch=sm_61`
for Pascal (`sm_60` for P100), `sm_70` for Volta, or `-arch=native`. Get this repository and the one NVIDIA sample
the commands use, if you have not yet:

```bash
git clone --branch v2026.12.20.2 https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus.git ~/how-to-enable-p2p-on-nvidia-gpus
```

Git's note about a "detached HEAD" is expected: the clone holds the release.

```bash
cd ~/how-to-enable-p2p-on-nvidia-gpus && git submodule update --init tools/cuda-samples
```

Then, in that checkout:

```bash
NV=/usr/bin/nvcc
$NV -O2 -arch=native tools/p2p_access.cu -o tools/p2p_access
$NV -O2 -arch=native tools/p2p_bandwidth.cu -o tools/p2p_bandwidth
$NV -O2 -arch=native tools/pcie_bandwidth.cu -o tools/pcie_bandwidth -lnvidia-ml
$NV -O2 -arch=native -I tools/cuda-samples/Common \
  tools/cuda-samples/cpp/5_Domain_Specific/p2pBandwidthLatencyTest/p2pBandwidthLatencyTest.cu \
  -o tools/p2pBandwidthLatencyTest
```

The byte-exact integrity test comes from the fork; its own `build.sh` only targets Turing and newer, so build it
directly. One file, at the fork commit it was run at on these cards (`25c929e`, an earlier one than
[procedure.md](procedure.md) step 8 pins now):

```bash
curl -fLO https://raw.githubusercontent.com/Cinderella-Man/geforce-dynbar1-p2p/25c929e8cfebe69f98fd07267aa28cab52b9a6b8/contrib/integrity/p2p-integrity.cu
$NV -O2 -std=c++17 -arch=native -o p2p-integrity p2p-integrity.cu -ldl
./p2p-integrity --list
./p2p-integrity --pair 0000:06:00.0 0000:07:00.0 --max-mib 4096
```

Use your own two addresses, as `--list` prints them. `--max-mib` sets the largest buffer: 4096 for the full 264-case
run, smaller on slow links (`--max-mib 64` runs 168 cases).

Expected: the last line is `RESULT PASS`. Check the [kernel log](glossary.md#kernel-log) afterwards for
`IO_PAGE_FAULT`, `DMAR`, `AER` and `Xid` lines: errors from the IOMMU, the PCIe links and the driver. A clean run
leaves none.

If it fails, or the log has `IO_PAGE_FAULT` or `DMAR` lines, check step 2 first
([troubleshooting](troubleshooting.md#peer-copies-faster-than-the-link-allows-or-io_page_fault-from-nvidia)). If the
first copy fails with `AER` lines, the board does not carry the traffic, as on the
[mining board](../reports/celeron-3865u_sunrise-point-lp_8x-p106-090-asm1184e_p106-090-chipset.md).

### 5. Your programs

**NCCL over this P2P** (PyTorch, vLLM, llama.cpp built with NCCL) needs no change on AMD; on an Intel board set
`NCCL_P2P_LEVEL=PHB` ([troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)). `NCCL_P2P_READ_ENABLE=1`
(each card reads from the other instead of writing into it) was about 6 % faster on two RTX 3090s on one AMD board and
slower on two readers' machines ([troubleshooting](troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)). It was not
measured on V100s or Pascal cards: set it only if your own timing says so. With a card in a chipset slot, as on both boards
below, leave it off (43 % slower with a chipset card, measured on RTX 3090s). This holds for Tesla V100 and Pascal
pairs alike.

**llama.cpp** gains most from being built with NCCL: [llama-cpp.md](llama-cpp.md). For these cards, build NCCL and
llama.cpp with CUDA 12.

**PyTorch on GTX 10 cards.** Use the build of the table in step 1. Two things on Ubuntu 26.04 that stop a PyTorch
install:

- `python3 -m venv` needs `sudo apt install python3-venv` first.
- `pip install torch` fails with `No space left on device`: `/tmp` is in RAM on 26.04 (3.6 GB on the test rig) and
  PyTorch's downloads do not fit. Point pip elsewhere: `mkdir -p ~/pip-tmp && TMPDIR=~/pip-tmp pip install ...`.

PyTorch on the GTX 1070 Ti: float32 matrix multiply and convolution matched a float64 CPU reference (largest relative
error 1.2e-6), and a small training run converged. Speed:

| | GTX 1070 Ti | RTX 2060 |
|---|---|---|
| float32 matrix multiply | **6.54** TFLOPS | 5.90 TFLOPS |
| float16 matrix multiply | 6.66 TFLOPS (no gain: Pascal has no tensor cores) | **26.19** TFLOPS |

**vLLM** on a Tesla V100: [the next section](#vllm-on-a-tesla-v100).

## vLLM on a Tesla V100

vLLM runs on a Tesla V100 through [volta-forever](glossary.md#volta-forever), also in one
[tensor-parallel](glossary.md#tensor-parallel-tensor-split-layer-split) group with a newer card. A V100 + RTX 3090
generated 2,197-2,206 tokens/s at batch 32 and 199 on one stream. The two cards get no P2P, so their exchange goes
through system RAM.

vLLM's own builds carry no code for Volta (0.33 and newer are built for CUDA 13 only, and its CUDA 12.9 builds left
Volta out too). [volta-forever](https://github.com/nbald/volta-forever) is a layer in front of NVIDIA's `libcuda`
that adapts CUDA 13 programs' GPU code for Volta as they load it. It runs them on a V100 with NVIDIA's 580: start the
program through its launcher, `vf python ...` or `vf vllm serve ...`. Its author ran vLLM on one V100 and SGLang on
two.

On a V100 next to a newer card (tested: a V100 + RTX 3090, vLLM 0.34 tensor parallel 2) the two cards get no P2P (two
generations), so NCCL goes through system RAM. NCCL must have code for both cards, which takes CUDA 12 (CUDA 13
compiles no sm_70):

```bash
git submodule update --init --depth 1 tools/nccl
# CUDA 12 (Ubuntu's nvidia-cuda-toolkit: add CUDA_HOME=/usr CUDA_LIB=/usr/lib/x86_64-linux-gnu CUDA_INC=/usr/include,
# and CUDARTLIB=cudart if /usr/lib/x86_64-linux-gnu/libcudart_static.a is missing);
# your cards' compute capabilities: 7.0 for the V100, 8.6 for an RTX 30, 7.5 Turing, 8.9 RTX 40
make -C tools/nccl -j8 src.build NVCC_GENCODE="-gencode=arch=compute_70,code=sm_70 -gencode=arch=compute_86,code=sm_86"
```

How vLLM starts then depends on the volta-forever you have.

### volta-forever built from its `main`: one process tree, vLLM's own start

With volta-forever built from its `main` (since `c37caa2`, 2026-11-30), every card runs through volta-forever and
vLLM starts its own way. Build it as its author gives it
([its README](https://github.com/nbald/volta-forever#build-and-test): Rust 1.88 or later and GCC; `fetch-all.sh
redist` downloads NVIDIA's CUDA 12.9.2 and 13.5.0 libraries, about 12 GB). Link its `scripts/vf` into `PATH` as `vf`.
Then, in this repository:

```bash
# in volta-forever's checkout: git clone https://github.com/nbald/volta-forever && cd volta-forever
#   scripts/build.sh && scripts/fetch-all.sh redist && scripts/build-forwarders.sh && scripts/vf doctor
export VF_AUDIT_MAP=libnccl.so.2=$PWD/tools/nccl/build/lib/libnccl.so.2 CUDA_DEVICE_MAX_CONNECTIONS=1
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1,2    # the RTX 3090 (GPU 1) and the V100 (GPU 2)
# an OpenAI-compatible server on port 8000
vf vllm serve Qwen/Qwen2.5-1.5B-Instruct --tensor-parallel-size 2 \
  --dtype float16 --attention-backend TRITON_ATTN --disable-custom-all-reduce
# or your own program, with LLM(..., tensor_parallel_size=2)
vf python offline.py
```

`VF_AUDIT_MAP` gives every process of the tree that NCCL, in place of the CUDA 13 one that PyTorch and vLLM bring
(`LD_PRELOAD` and `VLLM_NCCL_SO_PATH` change nothing under `vf`). A CUDA 12 NCCL is needed: vLLM's own CUDA 13 one has
no V100 code, so volta-forever hands it to the driver as PTX, which the driver compiled for 14 minutes before the
server answered.

Its release v0.1.6 breaks cuBLAS in such a process (below); `main` fixes that
([nbald/volta-forever#27](https://github.com/nbald/volta-forever/issues/27)): a library keeps each card's own code, and
the driver picks per card.

Tested 2026-12-01 at volta-forever `2cd5e9b`, with Qwen2.5-1.5B-Instruct in float16 on the V100 + RTX 3090 (both PCIe
3.0 x4). It read prompts (prefilled) at 7,115-7,119 tokens/s and generated 2,197-2,206 tokens/s at batch 32, 199 on
one stream, with either card first. One process per card in the same session gave 7,049-7,058, 2,202-2,207 and 199.
`vf vllm serve` was ready in 75 seconds, gave the same answers as one process per card, and generated 2,171 tokens/s
for 32 requests at once.

### volta-forever's release v0.1.6: one process per card

With release v0.1.6, volta-forever runs only in the V100's process. In a process on the newer card v0.1.6 breaks
cuBLAS: the machine code cuBLAS loads for that card is replaced by code for the V100 (fixed on its `main`, above). So
vLLM's own start, one environment for all its workers, fails.
[tools/vllm-volta](../tools/vllm-volta) starts one process per card instead, each seeing only its own card, the
V100's through volta-forever, the others natively, all with the NCCL built above:

```bash
# an OpenAI-compatible server on port 8000: rank 0 on the RTX 3090 (GPU 1), rank 1 on the V100 (GPU 2), nvidia-smi's numbers
tools/vllm-volta --gpus 1,2 --nccl tools/nccl/build serve Qwen/Qwen2.5-1.5B-Instruct --dtype float16 \
  --attention-backend TRITON_ATTN
# or your own program, with LLM(..., tensor_parallel_size=2, distributed_executor_backend="external_launcher")
tools/vllm-volta --gpus 1,2 --nccl tools/nccl/build run python offline.py
```

volta-forever's `vf` must be on the `PATH` (its `install.sh` puts it in `~/.local/bin`), or give `--vf <path>`.
`--dry-run` prints each process's environment and command: `CUDA_VISIBLE_DEVICES`, the NCCL through `LD_PRELOAD` and
`VLLM_NCCL_SO_PATH` (and volta-forever's `VF_AUDIT_MAP=libnccl.so.2=...`, in place of its own CUDA 12 NCCL),
`CUDA_DEVICE_MAX_CONNECTIONS=1`, and for `serve` vLLM's multi-node mode with a "node" per card on this machine
(`--nnodes`, `--node-rank`, `--headless` after the first); for `run`, `RANK`, `WORLD_SIZE`, `LOCAL_RANK`,
`MASTER_ADDR` and `MASTER_PORT` as `torchrun` sets them, for vLLM's `external_launcher`.

Tested 2026-11-29 with v0.1.6: the V100 + RTX 3090 read prompts (prefilled) at 7,048 tokens/s and generated 2,210
tokens/s at batch 32, 199 on one stream, started by the launcher as by hand (the same answers). Its `serve` was ready
in under a minute and a half and generated 2,179 tokens/s for 32 requests at once.

[VRAMShare](https://github.com/Cinderella-Man/vramshare/blob/main/docs/nccl.md#vllm-on-a-tesla-v100-through-volta-forever)
(memory sharing instead of system RAM, not P2P) took the same pair to 8,138 and 2,372.
Pascal and older cards run no vLLM at all.

## Not tested yet

- Other Pascal models (GTX 1060, 1070, 1080, 1080 Ti, P102/P104 mining cards). Same driver code path as the P106-090,
  so they should behave the same on a board that routes the traffic; run the integrity test before relying on it.
  The Tesla P40 has
  [the outside report](../reports/2x-xeon_x99_4x-tesla-p40.md).
- Two different Pascal chips (for example GTX 1070 Ti + P106-090). The driver needs `ForceP2P` for that, and CUDA the
  chip-ID shim.

## Moved from this page

Sections that were on this page, for older links:

| Section | Now in |
|---|---|
| <a id="outside-report-four-tesla-p40s-on-a-dual-socket-x99"></a>Outside report: four Tesla P40s on a dual-socket X99 | [reports/2x-xeon_x99_4x-tesla-p40.md](../reports/2x-xeon_x99_4x-tesla-p40.md) |
| <a id="volta-two-tesla-v100s"></a><a id="two-tesla-v100s-on-a-b450-board-data-lost-until-the-iommu-was-in-passthrough-mode-works"></a><a id="results-with-passthrough"></a><a id="as-found-p2p-works-but-data-is-lost"></a>Two Tesla V100s on a B450 board: data lost until the IOMMU was in passthrough mode (works) | [ryzen7-5700x_asus-tuf-gaming-b450-plus-ii_tesla-v100-32gb_tesla-v100-32gb-chipset.md](../reports/ryzen7-5700x_asus-tuf-gaming-b450-plus-ii_tesla-v100-32gb_tesla-v100-32gb-chipset.md) |
| <a id="p2p-on-the-test-rig-two-p106-090s-verified"></a><a id="two-p106-090s-in-the-test-rig-nothing-forced-works"></a>Two P106-090s in the test rig, nothing forced (works) | [ryzen9-3900x_msi-mpg-b550-gaming-plus_p106-090_p106-090-chipset.md](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_p106-090_p106-090-chipset.md) |
| <a id="the-test-on-a-mining-box-the-driver-said-yes-the-hardware-said-no"></a><a id="nine-p106-090s-on-a-mining-board-the-driver-said-yes-the-board-said-no-does-not-work"></a>Nine P106-090s on a mining board: the driver said yes, the board said no (does not work) | [celeron-3865u_sunrise-point-lp_8x-p106-090-asm1184e_p106-090-chipset.md](../reports/celeron-3865u_sunrise-point-lp_8x-p106-090-asm1184e_p106-090-chipset.md) |
