<a id="troubleshooting"></a>
# Troubleshooting: what the line on your screen means, and what to do

- **What you get:** for every problem met so far, what you see, what it means and what to do. The cause and where it was
  found come after.
- **Who it is for:** you followed [the procedure](procedure.md) and a step stopped, the machine froze, nothing arrives
  on the other card, or it is not faster.
- **How to use it:** search this page for the line on your screen, or pick the moment it happened in the index. Words
  you do not know are in the [glossary](glossary.md).

Is your problem not here? [Report it](../README.md#problems-and-reports). Where each entry came from:
[results](results/README.md#where-each-troubleshooting-entry-came-from). The entries below stand in the order the
problems were found, so use the index or the search to reach yours.

**Before anything**

- [Windows, or Linux under Windows (WSL2): nothing to install, no `nvidia`
  module](#windows-or-linux-under-windows-wsl2-nothing-to-install-no-nvidia-module)
- [A card's link shows `Width x2 (downgraded)` in a x4 slot, or x8 in a x16
  slot](#one-pair-runs-at-half-the-speed-of-the-others)

**While installing the driver** (step 3)

- [`apt install nvidia-driver-620-open` stops with `Unable to satisfy dependencies` and `nvidia-kernel-common-620
  Conflicts nvidia-kernel-common`](#step-3-apt-stops-nvidia-kernel-common-620-conflicts-nvidia-kernel-common)

**While building** (the driver, or a CUDA program)

- [The build stops with errors around `struct nv_cxl`, or at `field 'cxlds' has incomplete
  type`](#make-modules-fails-in-the-cxl-code)
- [Everything compiles, then the last step fails: `pahole: not found`, BTF
  generation](#make-modules-fails-at-the-very-end-btf)
- [A CUDA program stops with `the provided PTX was compiled with an unsupported
  toolchain`](#a-cuda-program-fails-the-provided-ptx-was-compiled-with-an-unsupported-toolchain)
- [A Vulkan test (`p2p_iomem`) finds no NVIDIA card, or `VK_ERROR_INITIALIZATION_FAILED`, on a machine with no
  desktop](#vulkan-finds-no-nvidia-card-on-a-machine-with-no-desktop)
- [vLLM's first start fails with `nvcc fatal : Unknown option '--compress-mode=size'`, or a CMake build with `ptxas
  fatal : Value 'sm_52'`: Ubuntu's older CUDA 12.4 is installed too](#a-build-or-vllms-first-start-picks-ubuntus-older-cuda-124).
  Or `nvcc --version` says `release 12.4` over SSH or under `sudo`, although step 5 put CUDA 13.5 on the `PATH`.

**While loading the patched driver** (the trial load)

- [Right after step 11b, `p2p-check.sh --pairs` prints `untested` and `static BAR1 on <both cards> (no
  RMForceStaticBar1=0 ...)`](#p2p-checksh---pairs-says-untested--static-bar1--no-rmforcestaticbar10-)
- [`nvidia-uvm.ko: File exists` during the swap](#nvidia-uvmko-file-exists-during-the-swap)
- [`p2p-load.sh` prints `holders:` with a list of processes, then `ABORT: GPUs still held; nothing
  unloaded`](#p2p-loadsh-refuses-gpus-still-held)
- [`p2p-load.sh` prints `nvidia.ko.sig not found`, then `ABORT: loaded nvidia (srcversion ...) is neither the stock
  driver nor the build`](#p2p-loadsh-nvidiakosig-not-found-then-neither-the-stock-driver-nor-the-build)
- [The load reports success, then the kernel log repeats `Unloading driver` and `loading NVIDIA UNIX Open Kernel Module`
  every few seconds](#the-driver-keeps-reloading-every-few-seconds). The integrity test then says `FAIL nvidia loaded`
  and `RESULT NO_P2P`.
- [Cards that ran stable drop out under load after the swap: `GPU has fallen off the bus` (`Xid
  79`)](#cards-fall-off-the-bus-after-p2p-loadsh-xid-79). Or a card on an x1 riser drops out seconds after the driver
  loads.
- [Every CUDA program fails with `cudaGetDeviceCount: invalid device ordinal`, although `nvidia-smi` lists the
  cards](#cudagetdevicecount-invalid-device-ordinal-with-one-gpu-that-failed-to-start)
- [RTX 20 or GTX 16 cards (Turing): `nvidia-smi topo -p2p r` shows `OK`, but `tools/p2p_access` prints
  `NO`](#turing-nvidia-smi-topo--p2p-r-shows-ok-but-cuda-has-no-peer-access), and the integrity test stops with `RESULT
  NO_P2P`.

**After a reboot** (the BAR1 resize, the boot install)

- [`nvidia-smi` shows `GNS` again](#nvidia-smi-shows-gns-again-after-a-reboot)
- [Driver options you wrote into `/etc/modprobe.d` do nothing: `grep Registry /proc/driver/nvidia/params` prints
  `RegistryDwords: ""`](#driver-options-do-nothing-after-a-reboot)
- [An Intel Core CPU: `nvidia-smi topo -p2p r` shows `TNS` between the cards, with a clean install and no error in the
  kernel log](#tns-between-two-cards-on-an-intel-core-cpu)
- [`p2p-install.sh` stops with `ABORT: the initramfs carries an nvidia
  module`](#p2p-installsh-refuses-abort-the-initramfs-carries-an-nvidia-module)
- [`p2p-install.sh` stops with `other modprobe.d lines set the options this install owns, or hook
  nvidia:`](#p2p-installsh-refuses-other-modprobed-lines-set-the-options-this-install-owns-or-hook-nvidia)
- [`p2p-install.sh` stops with `ABORT: these depmod.d lines are read after /etc/depmod.d/p2p.conf and override the same
  modules`, and names `zz-vramshare.conf`](#p2p-installsh-refuses-etcdepmoddzz-vramshareconf-overrides-nvidia-drm). Or
  `p2p-check.sh` says `modprobe resolves nvidia-drm to` a file under `updates/vramshare`.
- [RTX 20 or GTX 16 cards (Turing): the journal of `geforce-bar1-resize` shows `resize failed (No space left on
  device)`](#turing-geforce-bar1-resize-logs-resize-failed-no-space-left-on-device), and BAR1 stays at 256 MB.
- [After the BAR1 resize the driver fails on every card: `kbusVerifyBar2_GM107: ... returned garbage`, `RmInitAdapter
  failed`](#after-the-bar1-resize-every-card-fails-kbusverifybar2_gm107--returned-garbage)
- [The kernel log says `BAR1 is smaller than VRAM; BAR1 P2P not
  advertised`](#kernel-log-dynbar1p2p--bar1-is-smaller-than-vram-bar1-p2p-not-advertised), and pairs with that card get
  no peer access.
- [Cards behind a PCIe switch: `geforce-bar1-resize` refuses with `is the boot VGA
  device`](#geforce-bar1-resize-refuses-every-card-behind-a-switch-is-the-boot-vga-device), and no card behind the switch
  grows.
- [Cards behind a PCIe switch: `geforce-bar1-resize` refuses a port with `is runtime-suspended` or `is in
  D3`](#geforce-bar1-resize-refuses-a-switch-port-is-runtime-suspended-or-is-in-d3)

**P2P is offered (`OK`), but the data is wrong or the machine resets**

- [Between two of the cards every write is lost and every read fails, with nothing in the kernel
  log](#nvidia-smi-topo--p2p-r-says-ok-but-nothing-arrives-between-two-cards). llama.cpp prints `0000...`.
- [The integrity test fails at its very end with `unspecified launch failure`, and the card is gone (`Xid
  154`)](#the-integrity-test-fails-at-the-very-end-and-the-card-is-gone)
- [One direction copies faster than the slot can carry, or the integrity test fails, and the kernel log has
  `IO_PAGE_FAULT` lines (AMD) or `DMAR` lines
  (Intel)](#peer-copies-faster-than-the-link-allows-or-io_page_fault-from-nvidia). NVMe drives may drop off during heavy
  writes.
- [Writes arrive, but everything read from the other card comes back as
  `0xffffffff`](#peer-reads-return-0xffffffff-writes-work)
- [RTX 50 cards with 16 GB (seen on an RTX 5060 Ti, and on an RTX 5070 Ti + RTX 5060 Ti): `OK` and peer access,
  but every copy loses its data](#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data), at a speed no
  link can carry.
- [The whole machine freezes and resets while a program uses P2P, and the next boot logs `data fabric sync
  flood`](#the-machine-resets-data-fabric-sync-flood). vLLM did it on its first prompt.

**It works, but it is slow, or a card does not go back to idle**

- [Copies between the cards reach only about 3 GB/s](#p2p-works-but-the-bandwidth-is-low-3-gbs)
- [One pair runs at half the speed of the others, everything else
  fine](#one-pair-runs-at-half-the-speed-of-the-others)
- [A server or board with two or more CPUs: `OK` and a clean integrity test, but copies between cards on different CPU
  sockets crawl at 0.23 GB/s](#two-cpu-sockets-p2p-works-but-slower-than-copying-through-system-ram). Or the pair shows
  `TNS`.
- [`p2p-check.sh --integrity` ends in `timed out (hung peer transfer?...)` and `STOPPED after the timeout: the GPUs may
  be wedged`](#p2p-checksh---integrity-times-out-on-a-slow-pair-every-case-clean), although every case was byte-exact.
- [After the integrity test one card stays in `P2` at about 165 W with 0 %
  use](#after-the-integrity-test-a-card-stays-in-p2-at-full-clocks)
- [P2P copies at 1.7 GB/s (or 3.4, or 6.9) where the slot carries 13, changing from run to run; `nvidia-smi`
  shows the card in `P8`, link generation 1](#p2p-copies-at-17-gbs-where-the-slot-carries-13-a-card-that-sat-idle)

**With NCCL** (PyTorch, vLLM, llama.cpp built with NCCL)

- [It is not faster with P2P: NCCL logs `via SHM/direct` although `nvidia-smi topo -p2p r` shows
  `OK`](#nccl-goes-via-shm-although-cuda-offers-peer-access). An Intel CPU, or three or more cards on an AMD CPU.
- [NCCL goes `via P2P/direct pointer`, but large messages are slower than through system
  RAM](#nccl-goes-via-shm-although-cuda-offers-peer-access). One card sits on an x4 link.
- [NCCL goes `via P2P/CUMEM` between cards on CPU lanes, but large all-reduces run no faster than the cards can
  write](#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)
- [vLLM or PyTorch is fast in one start and slower in the next, with nothing
  changed](#nccl-slower-in-some-starts-than-in-others-the-cards-were-idle-when-it-started): the cards were idle when
  NCCL started.
- [llama.cpp (or another NCCL program) stops at its first exchange, both cards at 100 % with little power drawn, after
  setting `NCCL_P2P_USE_CUDA_MEMCPY=1`](#nccl-hangs-at-the-first-exchange-with-nccl_p2p_use_cuda_memcpy1)
- [With VRAMShare's NCCL fork, a process of a job died and `ncclCommAbort` or a shrink in the others never
  finishes](#nccl-fork-the-other-processes-hang-after-one-died)
- [One process drives several cards: a CUDA graph of a few hundred NCCL calls never finishes, `cudaGraphLaunch` does
  not return](#one-process-several-cards-a-cuda-graph-of-hundreds-of-nccl-calls-never-finishes)
- [On a Tesla M40 (Maxwell), PyTorch or another NCCL program stops at the start with `Cuda failure 'operation not
  supported'` (`init.cc:519`), or at the first exchange with `Cuda failure 'named symbol not
  found'`](#a-maxwell-card-tesla-m40-nccl-stops-at-the-start)
- [A program stops with `unspecified launch failure` during heavy P2P traffic, the kernel log shows `TLB invalidation
  failed` and `GPU is probably locked`, and the card is gone until a reboot](#a-card-locks-under-long-p2p-transfers-tlb-invalidation-failed-then-gpu-is-probably-locked): seen on six Turing cards with
  large llama.cpp batches.

**With three or more cards**

- [`cudaMalloc` fails with out of memory long before the cards are full, with peer access between all
  cards](#three-or-more-cards-cudamalloc-runs-out-of-memory-with-peer-access-between-all-of-them), for example in
  llama.cpp with `GGML_CUDA_P2P=1`.
- [NCCL goes `via SHM/direct` with three cards on an AMD board, although two of the same cards went `via
  P2P/direct`](#nccl-goes-via-shm-although-cuda-offers-peer-access)
- [`OK` for every pair, but between two of the cards nothing
  arrives](#nvidia-smi-topo--p2p-r-says-ok-but-nothing-arrives-between-two-cards)

**After an update, or when going back to the stock driver**

- [`Driver/library version mismatch` after an update](#driverlibrary-version-mismatch-after-an-update)
- [On another kernel, `make modules` stops at `field 'cxlds' has incomplete type`](#make-modules-fails-in-the-cxl-code)
- [`p2p-fallback.sh` stops with `ABORT: restore the RMForceStaticBar1=0 option
  first`](#p2p-fallbacksh-refuses-restore-the-rmforcestaticbar10-option-first)
- [`p2p-fallback.sh` ends in `verification failed`, with the modules listed as
  `MISSING`](#p2p-fallbacksh-fails-its-verification-modules-missing--want-stock)

## `make modules` fails in the CXL code

**You see:** the build of `geforce-dynbar1-p2p` stops with errors in `nv-linux.h` / `nv-pci.h` around `struct nv_cxl`
(`struct cxl_dev_state`, `cxl_memdev`). Or it stops at `common/inc/nv-linux.h:1280: field 'cxlds' has incomplete type`.

**What it means:** the driver source does not fit the CXL code of your kernel. Either you are building NVIDIA's plain
source instead of this guide's fork of the [patched driver](glossary.md#stock-driver-patched-driver), or the tree still
holds build results from another kernel. This is an error of the 615.71.09 sources: NVIDIA's 620.73.04 code, which the
pinned build is made from, carries the fix itself, so the check below is for a 615.71.09 tree.

**What to do:** check that the fix is in your tree:

```bash
grep -n 'NV_CXL_CXL_H_PRESENT.*NV_CXL_INIT_SUPPORTED' kernel-open/common/inc/nv-linux.h kernel-open/common/inc/nv-pci.h
```

If it prints nothing, you are building plain upstream, without the fix. Take the fork at the commit that [procedure step
8](procedure.md#8-get-the-patched-driver-source) pins.

If the fix is there, build from a clean tree, as step 17 does after a kernel update (`make clean` removes
`kernel-open/conftest/`):

```bash
make clean && make modules -j"$(nproc)"
```

**Why it happens:** Linux 7.0 has `<cxl/cxl.h>` and `<cxl/pci.h>`, so the driver's conftest defines
`NV_CXL_CXL_H_PRESENT`. The conftest is the part of the build that tests what your kernel offers. But the kernel's CXL
API is not the one the 615.71.09 sources were written for. The headers are guarded only on "header present", not on "API
usable". The fix is in the fork as commit
[`9504c3e`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/9504c3e0237a2a46c24cb43664b1654b5222a3b3). It
adds `&& defined(NV_CXL_INIT_SUPPORTED)` to the four guards and is cherry-picked from [Ubsefor's commit
`0e23c574`](https://github.com/Ubsefor/open-gpu-kernel-modules/commit/0e23c574b430c27d7b5ae394bc6ca488aff346cd).

**Where it was found:** the same error with the fix in the tree comes from an outside report ([two RTX 3090s on a
Huananzhi X99-F8](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md)). It stopped at
`common/inc/nv-linux.h:1280: field 'cxlds' has incomplete type` with the guards above in place. The tree's
`kernel-open/conftest/` had been generated on another kernel, and its results described that kernel's CXL headers, not
the running one's. The reporter moved the old `conftest/` aside, and also took `cxl/cxl.h` and `cxl/pci.h` out of
`kernel-open/header-presence-tests.mk`; with a fresh conftest that second change should not be needed (not checked
here).

## `make modules` fails at the very end (BTF)

**You see:** everything compiles, and the final [module](glossary.md#kernel-module-nvidia-drm) step fails (`pahole: not
found` / BTF generation).

**What it means:** a small build tool, `pahole`, is missing.

**What to do:**

```bash
sudo apt install -y pahole
```

Then run `make modules` again.

With `pahole` installed, two kinds of lines still show up and are harmless: `nvidia-modeset.o: warning: objtool: ...`
and `Skipping BTF generation for nvidia-uvm.ko due to unavailability of vmlinux`.

**Why it happens:** Ubuntu's kernel is built with `CONFIG_DEBUG_INFO_BTF_MODULES=y`. Building an external module then
needs `pahole`, which is not installed by default.

## A CUDA program fails: `the provided PTX was compiled with an unsupported toolchain`

**You see:** a [CUDA](glossary.md#cuda-and-vulkan) program, for example `p2pBandwidthLatencyTest`, prints the
connectivity matrix, then `Cuda failure ...: 'the provided PTX was compiled with an unsupported toolchain.'` Programs
that only copy memory (no GPU kernels), like this repository's `p2p_access`, `p2p_bandwidth`, `pcie_bandwidth` and
`staged_baseline`, are not affected. Its `p2p_patterns`, `p2p_iomem` and `p2p_peermap` run GPU kernels and can be
affected: build them as below.

**What it means:** the program was built with a CUDA toolkit that is newer than the driver supports. It has nothing to
do with [P2P](glossary.md#p2p-peer-to-peer-peer-access) or the patched modules: the stock driver does the same.

**What to do:** compile native code for your cards so nothing is JIT-compiled, that is, compiled by the driver when the
program starts:

```bash
nvcc -O2 -arch=native ...
```

`-arch=sm_86` also works for RTX 30-series cards. Check with `cuobjdump --list-elf <binary>`: it must list an `sm_86`
cubin.

**Why it happens:** the CUDA toolkit is newer than what the driver supports: 13.5 against this guide's earlier driver
615.71.09 (13.4; `nvidia-smi` shows `CUDA UMD Version: 13.4`). A plain `nvcc` build of an RTX 3090 program carries PTX
that the driver has to JIT-compile, and the driver refuses PTX from a newer toolkit. Driver 620.73.04 supports 13.5.

## `p2p-load.sh` refuses: GPUs still held

**You see:** `holders:` lists processes, then `ABORT: GPUs still held; nothing unloaded`.

**What it means:** programs still have the cards open, so the script left the driver as it was.

**What to do:** run over SSH, then:

```bash
sudo systemctl stop display-manager
sudo systemctl stop nvidia-persistenced && sudo systemctl mask nvidia-persistenced
sudo fuser -v /dev/nvidia* /dev/dri/* 2>&1
```

You have to *mask* persistenced, not just stop it. A stopped persistenced is started again.

**Why it happens:** the desktop (gnome-shell, Xwayland) and `nvidia-persistenced` keep `/dev/nvidia*` / `/dev/dri/*`
open. udev's `71-nvidia.rules` starts persistenced again on every nvidia driver `add` event
(`ENV{SYSTEMD_WANTS}="nvidia-persistenced.service"`), and so does any unit with `Wants=nvidia-persistenced.service`.

## `nvidia-uvm.ko: File exists` during the swap

**You see:** `insmod: ERROR: could not insert module .../nvidia-uvm.ko: File exists` during `p2p-load.sh`.

**What it meant on [one CachyOS machine](../reports/xeon-e5-1680v2_huananzhi-x79-zhizun_2x-rtx3060-ga106.md):** a service ran
`nvidia-smi` every second. The stock modules loaded again between the unload and the load of the patched ones.
A single check for programs holding the cards can miss a service that opens them briefly.

**What to do:** stop monitoring services and timers that poll the cards before the swap, even if the last
`fuser` check printed nothing. Check which modules are loaded with `sudo contrib/p2p-check.sh` before going on.

## The driver keeps reloading every few seconds

**You see:** right after `p2p-load.sh` reports success, the [kernel log](glossary.md#kernel-log) repeats this block
every ~4 seconds:

```
[nvidia-drm] [GPU ID 0x00002b00] Unloading driver
nvidia-modeset: Unloading
nvidia-nvlink: Unregistered Nvlink Core, major device number 510
NVRM: loading NVIDIA UNIX Open Kernel Module for x86_64  615.71.09  Release Build  (dvs-builder@...)
nvidia-modeset: Loading NVIDIA UNIX Open Kernel Mode Setting Driver ...
(udev-worker)[...]: nvidia: Process '/sbin/modprobe -r nvidia-modeset' failed with exit code 1.
```

`dvs-builder@...` is NVIDIA's stock build. Your own build shows `(<you>@<host>)`. An [integrity
test](glossary.md#integrity-test) run then fails, because `nvidia` and `nvidia-uvm` are the stock ones:

```
FAIL nvidia loaded: '040E903CBCB6AA48C223679', not the srcversion of .../kernel-open/nvidia.ko
FAIL nvidia-uvm loaded: '4D46B930398C9ECEC64A213', not the srcversion of .../kernel-open/nvidia-uvm.ko
...
RESULT NO_P2P 0000:04:00.0 0000:2b:00.0
```

**What it means:** two of Ubuntu's own udev rules keep each other going. They run a command whenever the NVIDIA driver
is loaded or unloaded: one unloads your patched driver, the other loads the stock driver in its place. The stock driver
is what stays.

**What to do:** override the rules file in `/etc` with the three `remove` lines commented out, then run the load again.

1. If the loop is already running, freeze it first:

   ```bash
   sudo udevadm control --stop-exec-queue
   sudo pkill -f '/sbin/modprobe.*nvidia'
   ```

2. Install the override:

   ```bash
   sudo cp /usr/lib/udev/rules.d/71-nvidia.rules /etc/udev/rules.d/71-nvidia.rules
   sudo sed -i '/^ACTION=="remove".*modprobe -r/ s/^/# /' /etc/udev/rules.d/71-nvidia.rules
   sudo udevadm control --reload-rules
   ```

3. Load again (steps 12-13 of [procedure.md](procedure.md)). `p2p-load.sh` resumes the udev queue itself at its end.

**Remove the override** once you no longer swap drivers at runtime:

```bash
sudo rm /etc/udev/rules.d/71-nvidia.rules && sudo udevadm control --reload-rules
```

**Why it happens:** Ubuntu's `/usr/lib/udev/rules.d/71-nvidia.rules` (from the driver packages) contains:

```
ACTION=="add",    DEVPATH=="/bus/pci/drivers/nvidia", RUN+="/sbin/modprobe nvidia-modeset"
ACTION=="remove", DEVPATH=="/bus/pci/drivers/nvidia", RUN+="/sbin/modprobe -r nvidia-modeset"
(the same pair for nvidia-drm and nvidia-uvm)
```

`p2p-load.sh` pauses udev (`udevadm control --stop-exec-queue`), runs `rmmod` on the stock stack, insmods the patched
build, and resumes udev. On resume udev replays the queued `remove` event. `modprobe -r nvidia-uvm` takes the patched
`nvidia-uvm` out, and with it `nvidia`, which is now unused. The queued or next `add` event then runs `modprobe
nvidia-modeset`, which resolves to the **stock** `.ko.zst` in `updates/dkms/` and loads stock `nvidia` as a dependency.
Each unload emits a new `remove` and each load a new `add`, so the two rules keep each other going. (The `modprobe -r`
"failed with exit code 1" lines show up because the rules run in parallel and race each other. The unloads still
happen.)

**How it was found** (in case it comes back in another form):

```bash
# who unloads modules: the delete_module syscall with the calling process
sudo bpftrace -e 'tracepoint:syscalls:sys_enter_delete_module { printf("DELETE_MODULE pid=%d ppid=%d comm=%s module=%s\n", pid, curtask->real_parent->tgid, comm, str(args->name_user)); }'

# every modprobe that is started, with its arguments
sudo bpftrace -e 'tracepoint:syscalls:sys_enter_execve /comm == "modprobe"/ { printf("MODPROBE ppid=%d %s %s %s\n", curtask->real_parent->tgid, str(args->argv[1]), str(args->argv[2]), str(args->argv[3])); }'

# the parent turns out to be a (udev-worker); its environment names the event
sudo tr '\0' '\n' < /proc/<ppid>/environ | grep -E '^(ACTION|DEVPATH|SUBSYSTEM|DRIVER|SEQNUM)='

# the rules that match
sudo grep -RniE 'modprobe.*(-r|--remove)|rmmod' /etc/udev/rules.d /usr/lib/udev/rules.d
```

**Where it was found:** on the test rig, where this was the big one: "something keeps restarting the kernel service".
The patched module was loaded once (18:16:47), and from then on only stock loads followed: about 1000 cycles until
19:26. The first integrity run then failed because `nvidia` and `nvidia-uvm` were the stock ones. After the override the
next `p2p-load.sh` (19:29:30) loaded the patched build, it stayed loaded, and the integrity test passed.

## `p2p-fallback.sh` refuses: "restore the RMForceStaticBar1=0 option first"

**You see:** `p2p-fallback.sh` stops with `ABORT: restore the RMForceStaticBar1=0 option first`.

**What it means:** a settings line that the scripts expect for each card is missing.

**What to do:** write the line by hand. See [procedure step
11b](procedure.md#11b-driver-dynamic-bar1-for-each-card-rmforcestaticbar10).

**Why it happens:** the scripts expect the per-card `RMForceStaticBar1=0` line in modprobe.d. It sets [dynamic
BAR1](glossary.md#static-and-dynamic-bar1), the way the patched driver uses each card's memory window
([BAR1](glossary.md#bar1-the-memory-window)). The [geforce-bar1-resize](glossary.md#geforce-bar1-resize) tool would
normally write it, but a stock-ReBAR RTX 3090 does not need that tool: it already gets its full window from [Resizable
BAR](glossary.md#resizable-bar-above-4g-decoding). The line is also gone after geforce-bar1-resize's `uninstall.sh`,
which removes every `RMForceStaticBar1=0` it wrote ([turing.md, Undo](turing.md#undo)): run `p2p-fallback.sh` before
`uninstall.sh`.

## `p2p-fallback.sh` fails its verification: modules `MISSING` / `WANT stock`

**You see:**

```
modules.dep resolves:
  nvidia MISSING
  nvidia-modeset MISSING
  ...
verification failed
```

**What it means:** the stock driver files are there. An older version of the script did not recognise the compressed
form Ubuntu keeps them in, and reported them as missing.

**What to do:** nothing by hand. The fix is already in the fork as commit
[`e5ad35d`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/e5ad35de7fe517ffa85ff6d057777be7cb9ff465), and
the commit that [procedure step 8](procedure.md#8-get-the-patched-driver-source) pins has it.

**Why it happens:** `resolution()` in `contrib/common.sh` only matched `/<module>.ko`. Ubuntu builds the stock DKMS
modules as `updates/dkms/nvidia.ko.zst` (`CONFIG_MODULE_COMPRESS_ZSTD=y`).

## `nvidia-smi` shows `GNS` again after a reboot

**You see:** after a reboot, `nvidia-smi topo -p2p r` shows [`GNS`](glossary.md#ok-gns-cns-tns-ns) (GPU not supported)
again.

**What it means:** the stock driver is running again. The [trial load](glossary.md#trial-load-boot-install) lasts only
until the next reboot.

**What to do:** to have the patched driver at every boot, do the boot install: [procedure step
16](procedure.md#16-boot-install-make-it-survive-a-reboot). To see which driver is loaded now:

```bash
for m in nvidia nvidia_uvm; do echo "$m loaded=$(cat /sys/module/$m/srcversion) stock=$(modinfo -F srcversion $m)"; done
```

When `loaded` equals `stock`, the stock driver is running.

**Why it happens:** `p2p-load.sh` swaps the running driver only. After a reboot `modprobe` resolves the stock DKMS
modules again.

**Where it was found:** that is how the test rig ended up the next morning.

On NVIDIA's own driver (the RTX 50 path) `GNS` after a reboot, with your options in `/etc/modprobe.d`, has another
cause: [the options do nothing](#driver-options-do-nothing-after-a-reboot).

## P2P works but the bandwidth is low (~3 GB/s)

**You see:** P2P works, but copies between the cards reach only about 3 GB/s.

**What it means:** the slowest [PCIe link](glossary.md#pcie-slot-lanes-x4-x8-x16) on the path between the cards sets the
speed. P2P cannot be faster than the slower card's link.

**What to do:** read each card's link:

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do echo "$d $(cat /sys/bus/pci/devices/$d/current_link_speed) x$(cat /sys/bus/pci/devices/$d/current_link_width) (max $(cat /sys/bus/pci/devices/$d/max_link_speed) x$(cat /sys/bus/pci/devices/$d/max_link_width))"; done
```

Read the link while the GPUs are busy. At idle they drop to 2.5 GT/s to save power, so a reading of `2.5 GT/s` at idle
means nothing. Unless a card stays at 2.5 GT/s while the copy runs: then it sat idle before the copy
([P2P copies at 1.7 GB/s](#p2p-copies-at-17-gbs-where-the-slot-carries-13-a-card-that-sat-idle)).

`./tools/pcie_bandwidth` measures each card's own link, between the card and [system RAM](glossary.md#system-ram).

**Where it was found:** on the test rig, where GPU0 sits in a B550 [chipset
slot](glossary.md#cpu-slot-cpu-lanes-chipset-slot) (`PCIe x4`, 3.0 through the chipset) and GPU1 in the CPU's x16 slot.

## `Driver/library version mismatch` after an update

**You see:** `Driver/library version mismatch` after a package update.

**What it means:** the two halves of the driver, the one in the kernel and the one that programs use, no longer have the
same version.

**What to do:** go back to 620.73.04, or fall back to stock (`p2p-fallback.sh --yes`, reboot). To keep it from
happening, hold the 620 packages ([procedure step 3](procedure.md#pin-the-driver-version)).

**Why it happens:** apt replaced the 620.73.04 userspace with another version, while the patched 620.73.04 kernel module
is still loaded. On this guide's earlier 615.71.09 build, the same happens when the 615 packages move to 620
([the way up](procedure.md#from-61571-09-to-62073-04)).

## `p2p-check.sh --pairs` says `untested ... static BAR1 ... (no RMForceStaticBar1=0 ...)`

**You see:** right after [procedure step 11b](procedure.md#11b-driver-dynamic-bar1-for-each-card-rmforcestaticbar10),
`contrib/p2p-check.sh --pairs` prints `untested (GA102 + GA102): ... then enable with: p2p-enable.sh ...; static BAR1 on
<both cards> (no RMForceStaticBar1=0 ...)`. It looks as if 11b did not work.

**What it means:** step 11b worked. The check looks at the driver that is running now, not at the file 11b wrote.

**What to do:** nothing to fix, and do not run `p2p-enable.sh`. Check that 11b's file is what modprobe reads (`sudo
modprobe -c | grep NVreg_RegistryDwordsPerDevice`) and carry on. After the trial load (step 13) or any reboot, `--pairs`
prints `verified (on, GA102 + GA102: both cards have passing integrity-test reports)` for RTX 3080, 3080 Ti, 3090 and
3090 Ti cards, or `on by default, untested (...)` for a GA102 card nobody has sent a report for yet.

**Why it happens:** the check judges the options of the **running** driver (the first line of its output says so). That
is still the stock driver loaded at boot, before 11b wrote its file:

```bash
grep -E '^RegistryDwordsPerDevice:' /proc/driver/nvidia/params
```

prints `RegistryDwordsPerDevice: ""`.

## `p2p-install.sh` refuses: `ABORT: the initramfs carries an nvidia module`

**You see:** the boot install ([procedure step 16](procedure.md#16-boot-install-make-it-survive-a-reboot)) stops in its
preflight with `ABORT: the initramfs carries an nvidia module; the driver must load from the root file system, after the
BAR1 resize`.

**What it means:** the stock NVIDIA driver is inside the initramfs, the small boot image the kernel starts from before
the disk is mounted. From there it would load first at every boot, ahead of the patched driver.

**What to do:** [procedure step 16a](procedure.md#16a-keep-the-nvidia-driver-out-of-the-initramfs): an `omit_drivers`
line in `/etc/dracut.conf.d/90-omit-nvidia.conf`, then `sudo update-initramfs -u -k "$(uname -r)"`. The script is right
to refuse; do not work around the check.

**Why it happens:** a fresh Ubuntu 26.04 install builds the initramfs with **dracut**. Its `drm` module (in hostonly
mode, the default) adds the KMS driver of every GPU it finds, so the stock `nvidia`, `nvidia-modeset`, `nvidia-drm` and
`nvidia-uvm` from `updates/dkms` end up in the initramfs, with their firmware. The stock driver then loads before the
root file system is mounted, and the patched modules installed there would never be used. A system upgraded from 24.04
keeps initramfs-tools, which leaves them out; that is why the original test rig never hit this. To see it:

```bash
sudo lsinitramfs /boot/initrd.img-$(uname -r) | grep -E '(^|/)nvidia(-drm|-modeset|-uvm|-peermem)?\.ko'
```

```bash
journalctl -b -o short-monotonic | grep -E 'Switching root|loading NVIDIA UNIX'
```

The second one shows `loading NVIDIA UNIX` before `Switching root.`.

## `p2p-install.sh` refuses: other modprobe.d lines "set the options this install owns, or hook nvidia"

**You see:** the boot install ([procedure step 16b](procedure.md#16b-install-and-reboot)) stops in its preflight with
`other modprobe.d lines set the options this install owns, or hook nvidia:` and the lines it found. One example, from an
outside report, is an `install nvidia /bin/false` line. A machine's own BAR1 service uses it to hold the driver back
until it has resized the windows.

**What it means:** another setup on this machine already sets the driver's options, or decides how the driver is loaded.
It would override the boot install or skip it, so the script refuses before changing anything.

**What to do:** let one tool own each job. There are two ways:

- For the BAR1 windows, use [geforce-bar1-resize](procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory) (step
  4b). It resizes them at boot before the driver loads, with no modprobe hook. With it in place, remove the other
  service and its `install nvidia` line, then run step 16b.
- Or keep your own setup and stay on the live load ([step
  13](procedure.md#13-trial-load-nothing-is-installed-a-reboot-returns-to-stock)), as the reporter did: a reboot returns
  to the stock driver.

**Why it happens:** the boot install writes `/etc/modprobe.d/zz-nvidia-p2p.conf` with the driver's options and relies on
`modprobe nvidia` loading its modules. A line elsewhere that sets `NVreg_RegistryDwords`, `NVreg_EnableResizableBar` or
`uvm_disable_hmm`, or an `install` / `remove` command for `nvidia`, would override that or skip it.

**Where it was found:** an outside report,
[geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1).

<a id="p2p-installsh-refuses-etcdepmoddzz-drmshareconf-overrides-nvidia-drm"></a>
## `p2p-install.sh` refuses: `/etc/depmod.d/zz-vramshare.conf` overrides `nvidia-drm`

**You see:** the boot install ([procedure step 16b](procedure.md#16b-install-and-reboot)) stops in its preflight with
`ABORT: these depmod.d lines are read after /etc/depmod.d/p2p.conf and override the same modules for <kernel>` and names
a line like `/etc/depmod.d/zz-vramshare.conf:4: override nvidia-drm ^7[.]0[.]0-44-generic$ updates/vramshare`. Or, the
other way round, `p2p-check.sh` FAILs with `modprobe resolves nvidia-drm to
/lib/modules/<kernel>/updates/vramshare/nvidia-drm.ko, not the boot install`.

**What it means:** [VRAMShare](https://github.com/Cinderella-Man/vramshare)'s boot install is on this machine, and it
loads its own `nvidia-drm` at every boot. This guide's boot install owns the same module, so each tool refuses the
other.

**What to do:** keep one boot install. For this guide's P2P, remove VRAMShare's boot install, then run step 16b and
reboot:

```bash
sudo vramshare-boot uninstall --yes
```

It moves its module, its depmod.d and modprobe.d files and its hooks to `/var/backups/vramshare/`, and runs `depmod`;
nothing is loaded or unloaded. Do not rename `zz-vramshare.conf` to get past the check: VRAMShare's hooks write it again
after the next kernel or driver update.

To have both at every boot, VRAMShare's change goes into this guide's build, under this one install: [procedure step
16c](procedure.md#16c-vramshare-too-one-build-one-install).

**Why it happens:** VRAMShare's `scripts/vramshare-boot install` loads VRAMShare's own `nvidia-drm` at every boot
([memory sharing](glossary.md#memory-sharing-vramshare) through a [dma-buf](glossary.md#dma-buf) for Vulkan and its
[NCCL fork](glossary.md#nccl-fork), not CUDA P2P), through that override line, in a file named to be read after
`p2p.conf`. Both installs would then own `nvidia-drm`. As two separate boot installs side by side they were never tested, so each
tool refuses the other. Both in one build and one install is step 16c, which ran over a reboot. `vramshare-boot install` refuses when this guide's boot install
owns the driver. The `p2p-check.sh` FAIL comes only from installing VRAMShare's anyway (its `--with-p2p` option).

## Turing: `geforce-bar1-resize` logs `resize failed (No space left on device)`

**You see:** with RTX 20 or GTX 16 cards ([Turing](glossary.md#card-generations)), `journalctl -b -u
geforce-bar1-resize` shows `<card> resize failed (No space left on device); left armed for the layout module (a PCIe
switch above it?)`, and BAR1 stays at 256 MB. On the test rig this happened in the CPU slot too, not only behind the
chipset.

**What it means:** the card's memory window could not be enlarged. The card's own USB-C controller sits in the same
address range and is in the way. On any card the same line also comes from **Above 4G Decoding** being off in the
BIOS: without it the firmware leaves no room for a larger window ([procedure step 1](procedure.md#1-bios)). Check
that setting first.

**What to do:** remove the card's USB-C controller and its UCSI function before the resize: [step T2 of the
procedure](procedure.md#t2-add-the-usb-c-pre-step). Do not try the remove-and-rescan of the whole [root
port](glossary.md#root-port-host-bridge-socket) instead; on the test rig that froze the machine.
For the large window alone, without P2P, the same step has its own guide:
[how-to-enable-resizable-bar-on-rtx-20-and-gtx-16-gpus](https://github.com/Cinderella-Man/how-to-enable-resizable-bar-on-rtx-20-and-gtx-16-gpus).

**Why it happens:** these cards have a USB-C controller (function `.2`) and a UCSI function (`.3`) next to the GPU, and
their 64-bit prefetchable address ranges sit in the same bridge window as BAR1. The kernel cannot grow a window that
holds another device's range. To see them:

```bash
lspci -D -d 10de: | grep -iE 'usb|ucsi'
```

## Turing: `nvidia-smi topo -p2p r` shows `OK`, but CUDA has no peer access

**You see:** after a trial load with P2P on, `nvidia-smi topo -p2p r` shows `OK`, but `tools/p2p_access` prints `NO`,
and the integrity test stops at once with `RESULT NO_P2P` and `FAIL integrity ...: no peer access although the pair is
opted-in`.

**What it means:** the driver [offers](glossary.md#offered-and-verified) P2P, but CUDA itself refuses this pair.

**What to do:** use the preload [shim](glossary.md#the-shim-the-patched-copy-of-libcuda), a small library loaded before
the program, in [step T5 of the procedure](procedure.md#t5-cuda-and-the-integrity-test), for the programs that should
use P2P. Two identical chips do not hit this; if they show the same symptom, the cause is something else. Two different
*architectures* (for example an RTX 2060 with an RTX 3060) the shim cannot help: CUDA refuses those pairs outright. What
works there: [mixed-generations.md](mixed-generations.md).

**Why it happens:** the two cards are **different chips** of the same generation (on the test rig TU104 + TU116, an RTX
2060 with a GTX 1650 SUPER). The kernel driver reports P2P as supported, but NVIDIA's closed CUDA library refuses peer
access between GPUs whose chip implementation differs.

## Peer copies faster than the link allows, or `IO_PAGE_FAULT` from nvidia

**You see:** CUDA reports peer access and `nvidia-smi topo -p2p r` shows `OK`, but `tools/p2p_bandwidth` measures one
direction faster than the slower card's PCIe link can carry, or the integrity test fails. The kernel log has lines like

```
nvidia 0000:07:00.0: AMD-Vi: Event logged [IO_PAGE_FAULT domain=0x0012 address=0x7000000000 flags=0x0020]
```

On Intel the same block shows up as a `DMAR` fault:

```
DMAR: [DMA Write NO_PASID] Request device [xx:00.0] fault addr ... [fault reason 0x05] PTE Write access is not set
```

**What it means:** the copy completes without the data. The [IOMMU](glossary.md#iommu-passthrough-iommupt), a part of
the CPU that checks which device may touch which memory, blocks one card's writes into the other. Neither the driver nor
CUDA reports an error: **the data is silently lost.**

**What to do:** put the IOMMU in passthrough mode: [procedure step 4](procedure.md#4-iommu-in-passthrough-mode).
Afterwards every IOMMU group must be `identity`:

```bash
cat /sys/kernel/iommu_groups/*/type | sort | uniq -c
```

Then repeat the copy test (both directions now at or below the link speed) and the integrity test.

**Why it happens:** the IOMMU translates device addresses (Ubuntu's default wherever the firmware turns the IOMMU on),
and it blocks one GPU's writes into the other GPU's memory.

**Where it was found:** on three machines.

- Two Tesla V100s with the stock driver: 6.6 GB/s into a card whose PCIe 2.0 x4 link carries at most 2 GB/s. The
  `IO_PAGE_FAULT` line above is that machine's.
- An outside report, four Tesla P40s on a dual-socket X99 board with the stock driver
  ([report](../reports/2x-xeon_x99_4x-tesla-p40.md)): the `DMAR` line above.
  There every copy, in both directions, came back wrong, and on PCIe 3.0 x16 links the speed looked normal: only the
  kernel log and a byte-by-byte check showed it.
- Another outside report, an RTX 3060 + RTX 2070 on an AMD X570 board
  ([report](../reports/ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md)), saw `AMD-Vi: IO_PAGE_FAULT` lines
  under load from both cards, and **NVMe drives dropping off during heavy writes**; both stopped with `iommu=pt`.

## `cudaGetDeviceCount: invalid device ordinal` with one GPU that failed to start

**You see:** every CUDA program fails at once with `cudaGetDeviceCount: invalid device ordinal` (`tools/p2p_access` from
before 2026-11-23 printed endless `GPU 0 -> GPU n: NO` lines instead), although `nvidia-smi` lists the GPUs. The kernel
log has, for one card:

```
NVRM: Xid (PCI:0000:05:00): 79, GPU has fallen off the bus.
NVRM: GPU 0000:05:00.0: RmInitAdapter failed! (0x25:0xf:1636)
```

**What it means:** one card failed to start. Its [Xid](glossary.md#xid) line says it [fell off the
bus](glossary.md#falls-off-the-bus). CUDA then gives up on all cards, not only on that one; `CUDA_VISIBLE_DEVICES` does
not help.

**What to do:** repair the card that failed and reboot. On the test rig that meant connecting the
[riser](glossary.md#riser-oculink-bifurcation-splitter)'s power. Until the next reboot, removing the failed card from
the PCI bus (every function of it, here `05:00.0` and its audio function `05:00.1`) lets CUDA start on the other GPUs:

```bash
for f in /sys/bus/pci/devices/0000:05:00.*; do echo 1 | sudo tee $f/remove; done
```

**Where it was found:** on the test rig. It was a display card on a mining riser in a PCIe x1 slot, most likely without
power on the riser.

## The machine resets: `data fabric sync flood`

**You see:** the whole machine freezes and resets while a program uses P2P. The kernel log just stops, and kdump saves
nothing. The next boot logs:

```
x86/amd: Previous system reset reason [0x08000800]: an uncorrected error caused a data fabric sync flood event
mce: [Hardware Error]: CPU 0: Machine Check: 0 Bank 5: bea0000000000108
```

(After a normal reboot the same line reads `software wrote 0x6 to reset control register 0xCF9`, with no machine check.)
On the test rig it first happened in vLLM with its custom [all-reduce](glossary.md#all-reduce) (on by default whenever
CUDA offers P2P), on the first prompt.

**What it means:** a program had both cards read each other's memory at the same time, with many threads, and the
machine could not take it. Why is not known. It was seen on two pairs of the test rig, each of two different chips with
one card behind the chipset: an RTX 2060 with a GTX 1650 SUPER (the Turing pair), and an RTX 3090 with the same
RTX 2060. Two identical RTX 3090s on the CPU lanes of an X570 board ran vLLM's own all-reduce clean in every run,
long prompts included ([the report](../benchmarks/vllm/README.md#two-rtx-3090s-on-an-x570-cpu-lanes-vllms-own-all-reduce-works)).
An RTX 3060 with an RTX 3090 on the board that reset, also two chips with one card behind the chipset, passed the
pattern test below and ran vLLM's own all-reduce without a reset
([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)). Any other pair is untested: run the pattern test below before
you rely on it.

**What to do:** with a card in a chipset slot, or two different chips, run vLLM with `--disable-custom-all-reduce`;
with [NCCL](glossary.md#nccl)'s P2P it ran clean for an hour. On the RTX 3060 + RTX 3090 that did not reset, vLLM's
own all-reduce served 32 chats 17 % slower than NCCL over P2P, so the setting is the faster choice there too. With
identical cards on CPU lanes, run the pattern test
below once; if it ends with `DATA OK`, leave vLLM's own all-reduce on: it is vLLM's fastest setting there. Other programs with their own P2P all-reduce kernels may read the same way. In your own code, have each GPU write
into the other's memory, or use `cudaMemcpyPeerAsync` (clean on the Turing pair), rather than letting both GPUs read
across at once.

To test a pair for it, **save your work first: on the test rig's mixed pair this resets the machine.**

```bash
nvcc -O2 -arch=native tools/p2p_patterns.cu -o tools/p2p_patterns
```

```bash
sync
```

```bash
tools/p2p_patterns rbi 30
```

For two different Turing chips, put the shim's two variables in front, as in [step T5 of the
procedure](procedure.md#t5-cuda-and-the-integrity-test). `BLOCKS=16 tools/p2p_patterns rbi 30` runs a lighter load.
Running `tools/p2p_patterns` without arguments lists the other modes. Every mode checks the data it moves and ends with
`DATA OK`, or `DATA WRONG` and exit status 1: run `r01` and `r10` first, to see whether reads work at all on your board.

**Why it happens:** the trigger is the kernels of **both GPUs reading each other's memory at the same time**, with many
threads. A kernel here is a program that runs on the card. Why the machine cannot take it is not known: it was seen only
on a pair of **two different chips** with one card **behind the chipset**, and either may be the reason (see below).
[`tools/p2p_patterns.cu`](../tools/p2p_patterns.cu) reproduces it without vLLM, on the Turing pair:

| Pattern | Result |
|---|---|
| One GPU's kernels read the other's memory, either direction | clean |
| One GPU's kernels read while the other's kernels write | clean |
| [Copy engines](glossary.md#copy-engine), both directions at once, reading or writing (`cudaMemcpyPeerAsync`) | clean (through Vulkan, reading both ways reset another pair once: below) |
| Both GPUs' kernels read each other's memory at once, 1 to 24 blocks x 512 threads | clean |
| Both GPUs' kernels read each other's memory at once, **36 blocks x 512 threads** | **reset within a second, twice** |

A sync flood is how an AMD CPU stops when an error on its internal interconnect (the data fabric) cannot be recovered; a
read whose answer never comes back is a typical way to get one. vLLM's custom all-reduce has each GPU read the other's
buffer on every call, with 36 x 512 threads. A small message while generating keeps only a few threads busy and got
through; a 1 MiB message for a prompt did not. The integrity test does not catch this: it reads in one direction at a
time. Every result: [p2p-patterns.txt](../benchmarks/vllm/results/2026-11-24-turing-pair/p2p-patterns.txt).

**Where it was found:** on the test rig. What each run showed, and what is still open:

**Copy engines reading both ways, outside CUDA:** on the same board on 2026-11-29,
[VRAMShare](https://github.com/Cinderella-Man/vramshare)'s NCCL fork had two cards' copy engines read each other's
memory at once through Vulkan (no CUDA peer access, no shim), one run per pair. An RTX 3090 behind the chipset with the
same RTX 2060, now on CPU lanes, **reset the machine** with the same two lines. The RTX 3090 with a Tesla V100 on CPU
lanes ran its whole test (about 20 s) with every result right, but at 0.89 GB/s, where writing the same way reached
2.71. So the copy-engine row above holds for CUDA's copies on the Turing pair; it does not make copy engines reading
both ways through this chipset safe ([VRAMShare's
entry](https://github.com/Cinderella-Man/vramshare/blob/main/docs/troubleshooting.md#the-machine-resets-data-fabric-sync-flood)).
Since then the fork chooses reading by itself only between two cards that both sit directly on CPU root ports, never
with a chipset card in the pair; on such pairs (two ports of one split CPU slot on this board, two CPU-lane slots of an
X570) both cards reading ran clean and faster than writing.

**CUDA's reset was tested only on the Turing pair**, and two things about it are unusual, so either may be the real
reason:

- **two different chips** (TU104 + TU116). CUDA offers peer access between them only through the shim, which makes it
  treat both cards as the same chip, and CUDA may rely on that chip identity for more than the one check the shim
  changes ([step T5 of the procedure](procedure.md#t5-cuda-and-the-integrity-test));
- **GPU0 behind the B550 chipset**, so every read from the other card needs an answer back through the chipset.

The copy-engine reset above needed no shim, but it was again a pair of two different chips (Ampere + Turing) with one
card behind the chipset, and again with the RTX 2060 in it. A pair of identical cards in the same slots, which needs no
shim, would tell these apart; it has not been tested yet. Until then, treat this as a risk for any pair, not as proven
for any pair but these two.

**An RTX 3060 with an RTX 3090 did not reset.** On the same board, an RTX 3060 on CPU lanes with an RTX 3090 behind
the chipset, two different Ampere chips through the shim, ran the pattern test clean: both cards' kernels reading
each other's memory at 8, 24 and 36 x 512 threads, 30 seconds at 36, every word right, at about 1 GB/s each way. Copy
engines reading both ways at once ran clean too (2.69 GB/s). vLLM's own all-reduce then ran twice without a reset
([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)). So a second chip through the shim and a card behind this
chipset do not reset the board by themselves. The RTX 2060 was in both pairs that did.

An outside report, not verified here, points to the chipset. On an Intel i5-10400 with a B460 board, two identical RTX
4060 Ti 16GB cards (no shim needed), one on CPU lanes and one behind the chipset (DMI 3.0), driver 620.70.06 and a
different P2P method: peer writes were byte-exact both ways (5.44 GB/s at once, as here), but **every peer read came
back as `0xffffffff`**, with no error and no hang ([next entry](#peer-reads-return-0xffffffff-writes-work)). So on both
boards, reads through the chipset are the weak spot; they just fail differently. The Intel chipset does not forward them
at all. The B550 forwards them, and they work at light load, but heavy reads in both directions at once reset the
machine.

## Windows, or Linux under Windows (WSL2): nothing to install, no `nvidia` module

**You see:** on Windows the procedure's commands do not exist. In WSL2 (Ubuntu under Windows) `nvidia-smi` lists your
cards, but `lsmod` shows no `nvidia` module, `modprobe nvidia` fails, there is no `/usr/src/nvidia-*` to build, and
`tools/which-setup.py` prints `Linux only: this is Linux under Windows (WSL2)`.

**What it means:** this guide patches NVIDIA's Linux driver. On Windows, and in WSL2, Windows' own closed NVIDIA
driver keeps the cards: WSL reaches them through a virtual device (`/dev/dxg`) and never loads NVIDIA's Linux kernel
modules.

**What to do:** install Ubuntu 26.04 beside Windows (dual boot; a second SSD is the simplest, and Windows stays as it
is), boot into it, and follow [the procedure](procedure.md) there. Your models, the cards and their memory are the
same; only the system that runs them changes.

## `TNS` between two cards on an Intel Core CPU

**You see:** on a PC with an Intel Core CPU (desktop or laptop), both cards in CPU slots, the patched driver loads
cleanly, the memory windows are large enough, the kernel log has no error, and `p2p-check.sh` says `SETUP OK`. But
`nvidia-smi topo -p2p r` shows `TNS` between the cards, and CUDA gives no peer access.

**What it means:** the driver refuses the pair on purpose. Intel's desktop and laptop CPUs pass writes between their
slots but not reads, and CUDA's peer access needs both. Nothing is wrong with your install, and no setting changes it:
P2P is impossible in these slots, on any driver, whatever the cards.

**What to do:** do not force it (`ForceP2P` with reads on gives wrong data with no error). What works instead, with
measured numbers: [intel.md](intel.md). In short: VRAMShare, which needs only the writes, or llama.cpp's default layer
split, which needs no P2P.

**Where it was found:** a reader's Core i9-10900KF with an RTX 3060 + RTX 3090
([the report](../reports/core-i9-10900kf_alienware-0n43jm_rtx3060_rtx3090.md),
[issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10)).

## Peer reads return `0xffffffff`, writes work

**You see:** writes into the other card's memory arrive byte-exact in both directions, but everything read from the
other card comes back as `0xffffffff`, in both directions. No error, no hang, nothing in the kernel log. Expect the
integrity test's read transfers (`load` and `pull`) and `tools/p2p_patterns r01` / `r10` to fail.

**What it means:** one card sits behind the board's chipset, and this chipset lets writes between the cards through but
not reads. Between two CPU slots of an Intel Core CPU the same happens, and there the driver refuses the pair
(`TNS`): [intel.md](intel.md).

**What to do:** there is no fix in software. Either put both cards on CPU lanes (a board that splits them x8/x8), or use
only software that writes into the other card. NCCL shows its mode at the end of each `via P2P/...` line with
`NCCL_DEBUG=INFO`: `/read` means it reads (on the test rig it wrote, `via P2P/CUMEM`). Never trust P2P on such a board
without the integrity test: the wrong data arrives silently.

**Why it happens:** the chipset passes peer writes on but not peer reads. A write needs no answer; a read needs one, and
the chipset does not route it between its own port and the CPU's. `0xffffffff` is what a PCIe read gets back when it
fails.

**Where it was found:** an outside report, not reproduced here: an Intel i5-10400 with a B460 board, one card on CPU
lanes and one behind the chipset. The [machine-reset entry](#the-machine-resets-data-fabric-sync-flood) has the rest of
that report.

## NCCL goes `via SHM` although CUDA offers peer access

**You see:** `nvidia-smi topo -p2p r` shows `OK`, CUDA reports peer access and the integrity test passes, but NCCL logs
`via SHM/direct` with `NCCL_DEBUG=INFO` and runs at system RAM speed. So do PyTorch and vLLM, which use NCCL. No error.

**What it means:** NCCL, the library that moves data between the cards for these programs, is not using P2P. It has its
own rule on top of CUDA's, and on your machine that rule picks [the detour through system
RAM](glossary.md#the-detour-through-system-ram).

**What to do:** once the integrity test has passed, allow P2P through the CPU:

```bash
export NCCL_P2P_LEVEL=PHB
```

Then check the `via` line again ([benchmarks](benchmarks.md#4-nccl-and-nccl-tests)). The NCCL inside PyTorch and vLLM
reads the same variable. VRAMShare's NCCL fork from release `.7` on needs no setting for three or more cards on an AMD
CPU: it allows P2P up to the CPU by itself wherever the driver offers it ([procedure step
15](procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p)). Upstream's README gives the same advice. (`SYS` would also allow pairs on two different CPU
sockets. On Intel's Xeon E5/E7 up to v4 the driver offers no P2P between those, and elsewhere it can be slower than
system RAM: [two CPU sockets](#two-cpu-sockets-p2p-works-but-slower-than-copying-through-system-ram).)

**P2P is not always faster:** on an X99 board with an RTX 3090 at PCIe 3.0 x16 and an RTX 3080 Ti at x4 ([outside
report](../reports/xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink.md)), NCCL 2.32.3 went `via
SHM/direct` by default and `via P2P/direct pointer` with `NCCL_P2P_LEVEL=PHB`, but large messages were slower with P2P
than through system RAM. Compare both with your own sizes ([benchmarks](benchmarks.md#4-nccl-and-nccl-tests)) before you
keep the variable.

**Why it happens:** NCCL has its own rule on top of CUDA's. By default it uses P2P only between cards behind the same
PCIe switch, not through the CPU, except on an AMD CPU with at most two GPUs. Two cards in separate CPU slots, or one
behind the chipset, are a path through the CPU ([`PHB`](glossary.md#phb-sys-node-pix-nv2) in `nvidia-smi topo -m`):

| CPU | Two cards through the CPU: NCCL's default |
|---|---|
| AMD, two GPUs (the test rig) | P2P |
| Intel | system RAM |
| AMD, three or more GPUs | system RAM (NCCL 2.26 and later; checked with three RTX 3090s and NCCL 2.32.6, below) |

The rule is in `ncclTopoCheckP2p` (`src/graph/paths.cc`). The Intel row holds in every version checked, 2.21.5 to
2.32.6.

**Where it was found:** an outside report on an Intel board, whose NCCL runs set `NCCL_P2P_LEVEL=PHB` ([four Tesla P40s
on a dual-socket X99](../reports/2x-xeon_x99_4x-tesla-p40.md)), and NCCL's
source. NCCL's choice was checked on the test rig, and seen on Intel hardware in a second outside report (below).

**Seen on Intel hardware:** with four RTX 2080 Ti on an X79 board ([outside
report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md)), NCCL went `via SHM` by default and
`via P2P/CUMEM` with `NCCL_P2P_LEVEL=SYS`. On one socket `PHB` is enough.

**Checked with three RTX 3090s** on an AMD X570 board (one card behind the chipset, two on CPU lanes), the patched
driver, NCCL 2.32.6 and llama.cpp's CUDA backend built with it
([three-cards.md](three-cards.md#llamacpp-build-it-with-nccl)): all three cards ran `via SHM/direct` although
`nvidia-smi topo -p2p r` showed `OK` everywhere, and `via P2P/direct` with `NCCL_P2P_LEVEL=SYS`. The cost of the default
there: 1,362 against 1,695 tokens per second on 2048-token prompts (+24 % with P2P), 51.0 against 54.7 generating (+7
%), the same perplexity chunk for chunk. Two of the same cards on their own went `via P2P/direct` without the variable,
as the table says. `PHB` is enough on one socket: on a single-socket AMD EPYC 7302 with three RTX 3090s (outside report,
[geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1)) `PHB` and `SYS` gave the same
speed, 3.2x on llama.cpp's prompts, and without the variable NCCL stayed on system RAM. There `nvidia-smi topo -m` said
`NODE` between cards on two of the CPU's root complexes and `PHB` within one; `PHB` covers both.

**Checked on the test rig** (a Ryzen with an RTX 2060 + RTX 3060 on the stock driver 615, which offers this pair no P2P,
so NCCL always ends at system RAM there): NCCL logs `P2P is disabled between connected GPUs` only when its own rule
allowed the pair and the driver then said no. With NCCL's description of the machine changed to an Intel CPU
(`NCCL_TOPO_FILE`), that line disappeared, in NCCL 2.32.6 and in PyTorch's NCCL 2.30.7 and 2.29.3, and it came back with
`NCCL_P2P_LEVEL=PHB`. That shows NCCL's choice, not what it costs: on the test rig's RTX 30 pairs (one card in a PCIe
3.0 x4 chipset slot) a 1 GiB all-reduce ran at 2.72-2.75 GB/s with P2P and 1.85-1.88 GB/s through system RAM
([benchmarks](benchmarks.md#4-nccl-and-nccl-tests)).

## After the BAR1 resize every card fails: `kbusVerifyBar2_GM107: ... returned garbage`

**You see:** with Turing cards (RTX 20, GTX 16), after geforce-bar1-resize grew the windows at boot ([procedure.md step
4b](procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory), with the Turing steps T1-T3), the driver fails on
every card:

```
kbusVerifyBar2_GM107: MMUTest BAR0 window offset 0x70e000 returned garbage 0x0
RmInitAdapter failed
```

With the stock 256 MB windows the same machine booted fine.

**What it means:** the enlarged memory windows landed at addresses the driver cannot reach on this board, so no card
starts.

**What to do:** first, **do not unload the driver to retry.** With every card failed, `modprobe -r nvidia_drm
nvidia_modeset nvidia_uvm nvidia` crashed the kernel there (stock 615.71.09: `BUG: unable to handle page fault ... RIP:
gpuGetRpc+0x2e [nvidia]`, after `Internal device object leak`). After `RmInitAdapter failed`, reboot.

Then see where your windows are: the firmware's placement at boot comes first in the log, the resize's after it.

```bash
sudo dmesg | grep -E 'root bus resource \[mem'
```

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do sudo dmesg | grep -E "$d: BAR [13] "; done
```

Windows that the resize moved far below where the firmware had them (here from `0x381f...` to `0xc...`) point to this.

**The fix (the reporter's):** reserve the part of the range below MMIOH, so Linux leaves it alone. MMIOH is the only
range from which this CPU forwards 64-bit addresses to the cards. The kernel option is `memmap=<size>$<start>`, with
`<start>` the start of the 64-bit root range and `<size>` the MMIOH base minus that start. On this board,
`0x380000000000 - 0xa40000000`:

```
memmap=0x37F5C0000000$0xa40000000
```

Your values differ: take `<start>` from the `root bus resource` line above, and the MMIOH base from where the firmware
put the 64-bit windows at boot (or from the CPU's registers). In `/etc/default/grub` the `$` must be written `\\\$`:

```
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash intel_iommu=on iommu=pt memmap=0x37F5C0000000\\\$0xa40000000"
```

After `sudo update-grub` and a reboot, `cat /proc/cmdline` must show `memmap=0x37F5C0000000$0xa40000000`, and `sudo
dmesg | grep 'E820 reservations'` must say `Using E820 reservations for host bridge windows`. Linux does that by default
when the BIOS is older than 2023; with a newer BIOS add `pci=use_e820`. On the reporter's board the four windows then
landed at `0x3800`, `0x3808`, `0x3810` and `0x3818_0000_0000`, and every card came up. That filled MMIOH: each card's 16
GiB BAR1 took 32 GiB of addresses there, so larger windows do not fit on that board.

**Why it happens:** the resize moved the windows to addresses the CPU does not pass on to PCIe. Linux places them
anywhere in the 64-bit range the firmware declares for the PCI root (ACPI `_CRS`; in `dmesg` as `root bus resource [mem
... window]`). On this board that range starts at `0xa40000000`, but the Xeon E5 v2 forwards 64-bit addresses only from
its MMIOH range, `0x380000000000-0x381fffffffff` (128 GiB, read from the CPU's registers). The firmware had put the 256
MB windows there; after the resize Linux took the lowest free addresses, from `0xc00000000` on, and the driver's first
read through them got nothing back.

**Where it was found:** an outside report, not reproduced here: four RTX 2080 Ti on an Intel X79 board with a Xeon
E5-2680 v2 ([report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md)).

## `p2p-load.sh`: `nvidia.ko.sig not found`, then `neither the stock driver nor the build`

**You see:** `p2p-load.sh` stops in its preflight with

```
modinfo: ERROR: Module /lib/modules/<kernel>/kernel/nvidia-595/bits/nvidia.ko.sig not found.
ABORT: loaded nvidia (srcversion ...) is neither the stock driver nor the build in .../kernel-open
```

**What it means:** leftover files of an older Ubuntu driver package confuse the script: it takes a signature file for
the stock driver module.

**What to do:** remove those packages ([procedure step 3](procedure.md#leftovers-of-ubuntus-prebuilt-modules)), then run
`p2p-load.sh` again. Fixed in the fork at `4c5a97a`, pinned since 2026-11-25: the scripts take only module files, so a
build from it is not stopped by these files. Removing the packages is still the clean state.

**Why it happens:** files left by Ubuntu's prebuilt 595 modules. `linux-objects-nvidia-595-<kernel>` and
`linux-signatures-nvidia-<kernel>` put object files and `nvidia.ko.sig` into `kernel/nvidia-595/bits/`, and they stay
installed after the switch to 615. The scripts look for the stock module by its file name, `nvidia.ko*`, and can take
the `.sig` for it. `p2p-rollback.sh` can trip over the same files.

**Where it was found:** an outside report, four RTX 2080 Ti on an X79 board
([report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md)).

## `nvidia-smi topo -p2p r` says `OK`, but nothing arrives between two cards

**You see:** P2P is offered for every pair (`OK`), but between two particular cards every write is lost and every read
fails, with nothing in the kernel log: no Xid, no [AER](glossary.md#aer), no IOMMU message. `p2pBandwidthLatencyTest`
shows it only as a latency of about 49 ms for that pair (its flag never lands); llama.cpp with `GGML_CUDA_P2P=1` across
those cards prints `0000...`. Every pair that includes a card on the CPU's lanes is byte-exact.

**What it means:** both of those cards sit in slots wired through the board's chipset, and on this board the two
cannot reach each other there. `OK` only says that P2P is offered.

**What to do:** find where each card hangs (`lspci -tv`; [boards.md](boards.md#the-route)) and keep at most one card
that uses P2P behind the chipset, the others on CPU lanes; or leave P2P off for that pair. Run the integrity test
([procedure step 14](procedure.md#14-integrity-test)) on every pair: `OK` from `topo` is not proof.

**Why it happens:** both cards sit behind the board's chipset. These chipsets do not pass traffic from one of their
slots to another; the IOMMU is not involved. On the B550 its ports answer it with "Unsupported Request", which the copying
card logs in its error registers (`lspci -vvv`, `UESta`). On the Z390 nothing is recorded anywhere, not even in the raw
registers (its firmware also keeps AER from Linux): the writes just vanish.

**Where it was found:** an outside report
([issue #5](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/5)): three RTX A2000s on an Intel
Z390, NVIDIA's stock driver 580; and on the test rig's AMD B550 with VRAMShare. Not every chipset does it: on an AMD
X570 two RTX 3060s behind the chipset passed the integrity test, in another outside report
([the report](../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md)).

## RTX 50 with 16 GB: `OK` and peer access, but copies lose their data

**You see:** with P2P forced on (NVIDIA's keys [`ForceP2P`](glossary.md#forcep2p), `RMForceP2PType`, or a driver patch
that does the same in its code), `nvidia-smi topo -p2p r` shows `OK` and `cudaDeviceCanAccessPeer` is 1, but every copy
between the cards silently loses its data: the destination stays as it was, and the copies report a speed no link can
carry (69-72 GB/s in the first report). No error anywhere. In a second report, `tools/p2p_patterns` printed
`DATA WRONG` in every test, at 51-72 GB/s, and reads from the other card returned `bad0fb00`.

**What it means:** on a 16 GB RTX 50 card, the mapping that NVIDIA's P2P needs does not fit into the card's memory
window, and the driver does not switch it on by itself. P2P is offered all the same, and the copies go nowhere. In the
second report static BAR1 was in place, but without `RMPcieP2PType=1` the driver used its default kind of P2P, not
the one through the memory window (the BAR1 kind), by the reporter's reading.

**What to do:** force static BAR1 with `RMForceStaticBar1=1`, together with `RMIncreaseRsvdMemorySizeMB` so the mapping
fits (drivers 610 and later; without it the card fails to initialize). The value comes from a formula in
geforce-bar1-resize's
[driver-option.md](https://github.com/Cinderella-Man/geforce-bar1-resize/blob/main/docs/driver-option.md#static-bar1-on-a-card-whose-bar1-equals-vram);
in the first report, `24` on 620.70.06 made the copies correct both ways, at about 48 MiB of memory per card. Then
check the data: the integrity test, or [`tools/p2p_patterns.cu`](../tools/p2p_patterns.cu) (`cewbi` and `cerbi`, each
ending with `DATA OK` or `DATA WRONG`), which needs only `nvcc`.

Also ask for the BAR1 kind of P2P: `RMPcieP2PType=1` with `RMForceP2PType=1`. In the second report, on 620.85.02,
static BAR1 alone was not enough: with `ForceP2P=0x11` and static BAR1, every test was still `DATA WRONG`. Adding
these two made every test `DATA OK`, at 18-21 GB/s on PCIe 5.0 x8. The first report's keys had them too. A third
reader with the same two cards, on a patched driver, did not need them: that patch sets the kind of P2P in its code
([compatibility](compatibility.md#rtx-5080--rtx-5060-ti-16-gb-on-an-asus-x670e)). So the keys matter on NVIDIA's own
driver. The lines
that worked in the second report (an RTX 5070 Ti and an RTX 5060 Ti; put in your own cards' addresses, from
`lspci -D -d 10de::0300`):

```
options nvidia NVreg_EnableResizableBar=1 NVreg_RegistryDwords="ForceP2P=0x11;RMForceP2PType=1;RMPcieP2PType=1"
options nvidia NVreg_RegistryDwordsPerDevice="pci=0000:01:00.0;RMForceStaticBar1=1;RMIncreaseRsvdMemorySizeMB=24;pci=0000:03:00.0;RMForceStaticBar1=1;RMIncreaseRsvdMemorySizeMB=24;"
```

After the reboot, check that the driver read them: `grep Registry /proc/driver/nvidia/params` lists them. If it
prints `""`, the driver loaded from the initramfs with an old copy of the options ([the fix](#driver-options-do-nothing-after-a-reboot)).

**Two 32 GB RTX 5090s** needed no reserved-memory setting, in a third report. There the formula comes out negative,
(32607 - 405 + 2) - (32768 - 512) = -52 MiB, so the mapping fits as it is. Static BAR1 and the BAR1 kind of P2P
were set all the same, and every test was `DATA OK` ([the report](../reports/threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md)).
Whether a 32 GB card needs static BAR1 forced at all was not tested. The lines that worked there:

```
options nvidia NVreg_RegistryDwords="ForceP2P=0x11;RMForceP2PType=1;RMPcieP2PType=1"
options nvidia NVreg_RegistryDwordsPerDevice="pci=0000:21:00.0;RMForceStaticBar1=1;pci=0000:c3:00.0;RMForceStaticBar1=1;"
```

That pair, two *different* RTX 50 chips, also needed the chip-ID shim before CUDA offered peer access at all
([procedure step T5](procedure.md#t5-cuda-and-the-integrity-test)).

**Why it happens:** NVIDIA's BAR1 P2P on Blackwell (the RTX 50 generation) needs static BAR1, a mapping of all of the
card's memory into its BAR1. The driver places that mapping 512 MiB into BAR1, so on a card whose BAR1 is only as large
as its memory (the 16 GB RTX 50 cards: BAR1 16384 MiB) it does not fit, and the driver does not turn it on by itself.

**Where it was found:** an outside report by tronx2100 in
[geforce-bar1-resize#4](https://github.com/noon-at-cgn/geforce-bar1-resize/issues/4) (an RTX 5060 Ti 16 GB, GB206), not
reproduced here: this guide has no Blackwell card. Seen on one card model; other 16 GB RTX 50 cards (an RTX 5080, an RTX
5070 Ti) are in the same position by the same reasoning, untested
([issue #4](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/4) has an RTX 5080 + RTX 5060 Ti
16 GB at `OK`, data not checked yet). The second report, by SharkEzz in
[issue #8](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/8), is an RTX 5070 Ti + RTX 5060 Ti
16 GB on NVIDIA's own 620.85.02: there the formula asked for the reserved-memory increase on the RTX 5070 Ti too (at
least 20), and the BAR1 kind of P2P was needed as well
([the report](../reports/ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md)). Not reproduced
here either. Whether each key is needed on its own was not tested. The third report, by csotherden in
[issue 11](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/11), is two RTX 5090s on NVIDIA's own 615.71.09: no
reserved-memory setting and no shim needed ([the report](../reports/threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md)).

## Cards fall off the bus after `p2p-load.sh` (`Xid 79`)

**You see:** one of two things.

- The cards ran stable on the stock driver, but after the live swap, under load, they drop off the bus: `NVRM: Xid
  (PCI:...): 79, GPU has fallen off the bus`.
- A card on a PCIe x1 riser falls off the bus a few seconds after the driver loads, at every boot, with the stock driver
  too.

**What it means:** in the first case the swap dropped the settings that kept your cards stable, such as power limits and
locked clocks. In the second the riser does not carry the link speed that the driver switches to.

**What to do:** reboot if a card already fell off the bus. Then:

- **After each live swap:** set persistence mode first and then your settings, or put them in `RESTORE_CMD` ([procedure
  step 13](procedure.md#13-trial-load-nothing-is-installed-a-reboot-returns-to-stock)).
- **A card on an x1 riser:** hold its link at 2.5 GT/s. A one-shot service does that: before the driver loads, it sets
  the Target Link Speed of the port above every NVIDIA card on an x1 link to 2.5 GT/s and retrains the link
  ([`tools/riser/x1-riser-gen1.sh`](../tools/riser/x1-riser-gen1.sh) with
  [`tools/riser/x1-riser-gen1.service`](../tools/riser/x1-riser-gen1.service)):

```bash
sudo install -m 0755 tools/riser/x1-riser-gen1.sh /usr/local/sbin/x1-riser-gen1
sudo install -m 0644 tools/riser/x1-riser-gen1.service /etc/systemd/system/
sudo systemctl enable x1-riser-gen1.service
```

It only touches cards on an x1 link; undo with `sudo systemctl disable x1-riser-gen1.service`. The NVIDIA driver must
not be in the initramfs ([procedure step 16a](procedure.md#16a-keep-the-nvidia-driver-out-of-the-initramfs)), or it
loads before the service runs. `Environment=X1_RISER_SPEED=2` in the service caps at 5 GT/s instead. A riser link that
logs correctable errors under load is worth capping a step lower.

**Why it happens:** the swap unloads the driver, and with it every setting `nvidia-smi` made at run time: power limits,
locked clocks, persistence mode. With `nvidia-persistenced` masked ([procedure step
12b](procedure.md#12b-stop-and-mask-nvidia-persistenced)), a setting made afterwards also lasts only while a program
holds the card.

**Another cause: a card on a PCIe x1 riser.** A GTX 1650 SUPER on a USB-cable x1 riser (the mining kind) fell off the
bus about 4 seconds after the driver loaded, at every boot, with the stock driver too: the card comes up at 2.5 GT/s and
the driver raises the link speed, which the riser did not carry. Held at 2.5 GT/s before the driver loads, it ran, at
about 0.2 GB/s each way.

Risers differ: the RTX A2000 in [another outside
report](#nvidia-smi-topo--p2p-r-says-ok-but-nothing-arrives-between-two-cards) ran at 8 GT/s on its x1 riser, also a
USB-cable one, but that link logged correctable errors (`RxErr`, `BadTLP` in `lspci -vvv`'s `CESta`, on the card and its
port) while the other links were clean: no margin left. The test rig's riser showed both sides: at 5 GT/s it ran (0
wrong words) but logged those errors from the driver start on, at 2.5 GT/s none.

**Where it was found:** the first cause in an outside report: four RTX 2080 Ti that need a clock lock to run stable
([report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md)). The riser is the test rig's.

## Three or more cards: `cudaMalloc` runs out of memory with peer access between all of them

**You see:** with peer access between every pair of three or more cards (for example llama.cpp with `GGML_CUDA_P2P=1`),
`cudaMalloc` fails with out of memory long before the cards are full. `nvidia-smi` shows free memory and free BAR1, and
the kernel log has nothing (from `b70b69c` on, a refusal logs `METHOD3: peer window refused`). On four RTX 2080 Ti (16
GiB BAR1 each) about 5.3 of 11 GB per card were usable. The integrity test passes, because it tests one pair at a time.

**What it means:** the cards are not full. An older build of the patched driver counted the memory that the cards open
to each other against a limit that is right for two cards and too low for more. The build this guide pins has the fix.

**What to do:** build from the fork at `b70b69c` or later (the guide pins a later one). With an older build, give peers
access to the buffers they exchange, not to whole cards. llama.cpp built with NCCL, without `GGML_CUDA_P2P`, does that
(NCCL maps only its own buffers), and the outside report then used all of the cards' memory. Peer access only within
pairs also works. A larger BAR1 raises the limit, where the board has room for it. Static BAR1 is no way around it: the
patched driver refuses P2P for a card with static BAR1.

**Why it happens** (builds up to `25c929e`): a check in the patched driver. Every allocation another card can reach gets
a window in its owner's BAR1, once, however many cards use it. Before it makes one, the driver adds up the peer memory
the *mapping* card already has open on *all* other cards, and compares that sum with the BAR1 size of *one* card, minus
64 MiB (`_nvGpuOpsDynBar1Create` in `nv_gpu_ops.c`; upstream calls it a rough early guard). With two cards that is the
right bound. With four, each card can map at most 16 GiB - 64 MiB of the other three cards' memory together:

| Allocated on each of four cards, every card mapping every other | Each card maps | Result (outside report) |
|---|---|---|
| 3000-5000 MiB | up to 15000 MiB | all ok |
| 5500-6400 MiB | 16500 MiB and more | the third card's allocation fails |
| 8192 MiB | 16384 MiB | the second card's allocation fails |

**Changed in the fork at `b70b69c`**, pinned since 2026-11-25: the count described above is now kept per other card, so
each card can map all of every other card's memory (BAR1 is at least as large as [VRAM](glossary.md#vram-video-memory)).
Checked on three RTX 3090s: the old build refused any allocation above 16352 MiB per card, `b70b69c` allowed 23552
([results](../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md)). This entry describes builds up to `25c929e`.

**Where it was found:** an outside report, four RTX 2080 Ti on an X79 board
([report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md)), explained from the patched
driver's source; not reproduced here, the test rig has two slots.

<a id="two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory"></a>
## Two CPU sockets: P2P works, but slower than copying through system RAM

**You see:** with builds up to `b70b69c`, `nvidia-smi topo -p2p r` shows `OK` for cards on different CPU sockets, and
the integrity test passes byte-exact, but peer copies crawl. On links running at PCIe 3.0 x16:

| 4 GiB between two sockets | Time | Speed |
|---|---|---|
| `cudaMemcpyPeer`, writing into the other card | 18.3 s | 0.23 GB/s |
| a kernel writing into the other card | 14.4-18.1 s | 0.24-0.30 GB/s |
| a kernel reading from the other card | 3.34 s | 1.3 GB/s |

Copies from system RAM to a card peak at a little over 12 GB/s on the same machine. A copy staged through system RAM
makes two such trips, and still comes out about 25 times faster than the peer writes (the reporter's estimate; the
staged copy was not timed as one number). During peer copies nvtop and `nvidia-smi` show about 0.24 GB/s of PCIe
traffic, and the cards 100 % busy at about twice their idle power: kernels waiting on the path. Turning off ACS and the
IOMMU together raised it to at most 0.4 GB/s. A slow pair can also make `p2p-check.sh --integrity` reach its time limit
([its entry](#p2p-checksh---integrity-times-out-on-a-slow-pair-every-case-clean)).

**What it means:** your machine has more than one CPU, and the two cards hang off different ones. Data between them has
to cross the link between the CPUs, and on Intel's older server CPUs that is far slower than the detour through system
RAM. The build this guide pins no longer offers P2P to such a pair: it shows `TNS` (topology not supported), and copies
go through system RAM by themselves.

**What to do:** first check your machine:

```bash
nvidia-smi topo -m
```

`SYS` between two GPUs means different sockets; `NODE`, one socket but different host bridges; `PHB`, one host bridge;
`NV#`, an NVLink bridge. The `NUMA Affinity` column is the card's socket (one NUMA node per socket, unless the firmware
splits sockets into several nodes). The reporter's server, three cards on three sockets and the bridged two on the
fourth (the last column cut):

```
        GPU0    GPU1    GPU2    GPU3    GPU4    CPU Affinity    NUMA Affinity
GPU0     X      SYS     SYS     SYS     SYS     0-23,96-119     0
GPU1    SYS      X      SYS     SYS     SYS     24-47,120-143   1
GPU2    SYS     SYS      X      SYS     SYS     48-71,144-167   2
GPU3    SYS     SYS     SYS      X      NV2     72-95,168-191   3
GPU4    SYS     SYS     SYS     NV2      X      72-95,168-191   3
```

The same from sysfs (`-1` when the firmware does not say):

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do echo "$d socket $(cat /sys/bus/pci/devices/$d/numa_node)"; done
```

`lspci -tv` shows the root port above each card: from Sandy Bridge-EP on, all root ports of one socket sit on one bus
(`00`, `40`, `80`, `c0` on a four-socket machine). On the reporter's server the cards `04`, `41` and `81` sit below root
port `03.0` of the first three buses, and `c1` and `c4` below `c0:03.0` and `c0:02.0`.

Then choose:

- **Put the cards that exchange data on one socket.** The board manual's slot table says which slot hangs off which CPU.
  Between two root ports of one socket the CPU's own I/O hub carries the traffic, and NVIDIA allows it: an outside
  report on a one-socket X79 measured 3.1-5.2 GB/s
  ([report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md)). One socket of a four-socket
  Xeon E7 has not been measured: in the report the only two cards on one socket are joined by an NVLink bridge, and CUDA
  copies between them over NVLink.
- **Otherwise let copies go through system RAM.** With the pinned build that happens by itself for these pairs. For
  NCCL, `NCCL_P2P_LEVEL=PHB` (or `NODE`) keeps P2P inside a socket ([NCCL
  entry](#nccl-goes-via-shm-although-cuda-offers-peer-access)).
- **To measure the slow path anyway**, set `ForceP2P=0x11` for the driver (`NVreg_RegistryDwords=ForceP2P=0x11`, in
  `EXTRA_NVIDIA_OPTS` of `contrib/config.sh` for a trial load). NVIDIA's own key then overrides the check, as in the
  stock driver. `p2p-check.sh` still skips the pair; run `contrib/integrity/p2p-integrity --pair <A> <B>` yourself.

**Other servers:** Intel from Skylake-SP on (UPI) and AMD EPYC are not in NVIDIA's list (below), and the patched driver
offers P2P across their sockets. Nobody has measured that with it: compare the integrity test's bandwidth line with a
copy through system RAM (`tools/staged_baseline.cu`) before you rely on it.

**Why it happens:** the path between the sockets. The data crosses the link between the CPUs (QPI on these Xeons), and
Intel's older server CPUs pass peer traffic over it very slowly. NVIDIA's own driver refuses it: for the root ports of
the X58/5520 IOH and of the Xeon E5/E7 generations from Sandy Bridge-EP to Broadwell-EP/EX (PCI device IDs
`3408`-`3411`, `3420`, `3421`, `3c02`-`3c0b`, `0e02`-`0e0b`, `2f01`-`2f0b`, `6f01`-`6f0b`; the report's cards sit on
`6f08` and `6f04`), it offers no P2P between cards under two different I/O hubs, which is one per socket, and shows
`TNS` (`_kp2pCapsGetStatusOverPcie` in `p2p_caps.c`). The Tesla P40s on a dual-socket X99 ([outside
report](../reports/2x-xeon_x99_4x-tesla-p40.md)) got exactly that from the stock
driver. The patched driver forces P2P on for its cards, and up to `b70b69c` that skipped this check along with the
chipset checks it has to skip for GeForce cards, so CUDA was offered the slow path.

How the numbers fit, as my reading and not measured here: 0.23 GB/s is one 64-byte write every 280 ns, about one round
trip between two sockets, as if each write waited for the one before. Reads can have several requests in flight and got
five times as far.

**Fixed in the fork at `acd74cf`** (pinned since 2026-11-25): the patched driver keeps NVIDIA's check. Such a pair shows
`TNS`, CUDA reports no peer access, copies go through system RAM by themselves (the fast path on these machines), the
kernel log gets one rate-limited `DynBar1P2P: ... peer on another Intel CPU socket (I/O hub)` line, and `p2p-check.sh
--pairs` says `not supported` and names both root ports. NVLink pairs and cards on one socket are not affected. Not yet
confirmed on a machine with two sockets: after the fix the reporter's `nvidia-smi topo -p2p r` shows the expected table,
`TNS` for the nine pairs between sockets and `OK` for the NVLink pair, but NVIDIA's own driver shows the same table, and
which of the two was loaded is not reported yet. With the pinned build the `peer on another Intel CPU socket` line above
is the sign that it was the patched driver.

**Where it was found:** an outside report by [gordan-bobic](https://github.com/gordan-bobic) ([issue
3](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/3)): five RTX 2080 Ti 22 GB in an HP
ProLiant DL580 Gen9 with four Xeon E7-8890 v4, each card on its own CPU root port. Explained from the driver's source;
not reproduced here (no machine with two sockets).

## After the integrity test a card stays in P2 at full clocks

**You see:** the integrity test passes, but afterwards one card does not go back to idle. `nvidia-smi` shows it in `P2`
at about 165 W, 1695 MHz graphics and 9501 MHz memory, 0 % use, no CUDA process left, `BAR1 Used` back at 1 MiB, while
the other card returns to `P8` (about 18 W). `nvidia-smi -q -d PERFORMANCE,CLOCK,POWER` gives `Idle: Active` as the
clocks event reason and `Unknown Error` for the maximum clocks; the fan field showed `ERR!` at first. In the report it
was the RTX 3090 on PCIe 3.0 x16; the RTX 3080 Ti on x4 went back to idle.

**What it means:** the card is stuck at full clocks with nothing running on it. A card left in `P2` with 0 % use draws
over 150 W more than at idle; in the report only a reboot ended it.

**What to do:** a reboot; both cards then idled in `P8` at 6.6 and 8.4 W. Check your cards after the integrity test:

```bash
nvidia-smi --query-gpu=index,pstate,power.draw,utilization.gpu --format=csv
```

**Did not help:** unloading `nvidia_uvm` (`sudo modprobe -r nvidia_uvm`), and `sudo nvidia-smi -i 1 -rmc` (resets the
memory clocks; it succeeded and changed nothing). Not tried: reloading the whole driver, or a GPU reset (`nvidia-smi
-r`).

**Why it happens:** the cause is not known.

**Where it was found:** an outside report ([RTX 3080 Ti + RTX 3090 on a Huananzhi
X99-QD3](../reports/xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink.md)), not seen here: on
three RTX 3090s on an AMD X570 (2026-11-28) all three were back in `P8` after the full integrity test.

## `p2p-check.sh --integrity` times out on a slow pair, every case clean

**You see:** on a slow pair, such as [two cards on two CPU
sockets](#two-cpu-sockets-p2p-works-but-slower-than-copying-through-system-ram), `p2p-check.sh --integrity` ends in
`FAIL integrity <A> <B>: timed out (hung peer transfer?...)` and `STOPPED after the timeout: the GPUs may be wedged`,
although every case that ran was byte-exact and the kernel log is clean. In the report it stopped at case 246 of 252.

**What it means:** the test ran out of time on a pair that is slow. Nothing hung, and no data was wrong.

**What to do:** run it again with a larger limit, for example

```bash
sudo INTEGRITY_TIMEOUT=7200 contrib/p2p-check.sh --integrity
```

(7200 s was enough in the report). Then compare the pair's bandwidth with copies through system RAM: a pair this slow is
better off without P2P.

**Why it happens:** the time limit for the whole pair, 1200 s plus `--max-mib`/2 seconds (3248 s at the default 4096
MiB), is for pairs that move several GB/s. At 0.23 GB/s the 4 GiB cases alone take longer.

**Fixed in the fork at `d8f11e2`** (pinned since 2026-11-25): when the limit for the whole pair is reached but every
complete case was byte-exact, no single transfer went over its own limit and the kernel log has no new events, the
script says `FAIL integrity <A> <B>: incomplete ... a slow peer path, not a hung one`, prints a larger limit estimated
from the cases done, and tests the next pair. A real hang still stops the run.

**Where it was found:** the outside report with five RTX 2080 Ti 22 GB on a four-socket server
([report](../reports/4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md)), the same one as
the two-socket entry.

## Kernel log: `DynBar1P2P: ... BAR1 is smaller than VRAM; BAR1 P2P not advertised`

**You see:** the kernel log has lines like

```
NVRM: dynBar1P2PLogRefusal: DynBar1P2P: GPU 0000:81:00: BAR1 is smaller than VRAM; BAR1 P2P not advertised for pair GPU2 <-> GPU3
```

and the pairs with that card get no peer access.

**What it means:** when the driver loaded, that card's memory window (BAR1) was smaller than its memory, so the patched
driver offers no P2P with it. Copies still work, through system RAM.

**What to do:** check each card's window:

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do echo "$d $(sudo lspci -vv -s $d | grep -oE 'Region 1:.*')"; done
```

and whether the resize ran at this boot:

```bash
journalctl -b -u geforce-bar1-resize --no-pager -o cat | grep 'armed and resized'
```

Then get the window grown before the driver loads: on RTX 20 and GTX 16 cards (Turing), the boot install ([procedure
step 16](procedure.md#16-boot-install-make-it-survive-a-reboot)) and a reboot, then the check in [turing.md
T3](turing.md#t3-reboot-and-check-the-windows). Each `Region 1` must be at least the card's memory.

**Why it happens:** at that boot the card's memory window (BAR1) was smaller than its memory. The patched driver needs a
window at least as large as the memory, so it refuses P2P for every pair with that card, on purpose: CUDA then reports
no peer access and copies through system RAM, instead of offering a peer access that would fail at the first copy. On
Turing the window is grown at every boot by geforce-bar1-resize; a boot where it did not run before the driver loaded,
or failed for that card, leaves the 256 MB window the card starts with. The address is the card with the small window;
`GPU2 <-> GPU3` are the driver's internal numbers for the pair.

The patched driver logs refusals only, at most 10 lines in 5 seconds; a pair that gets P2P adds nothing to the log. With
the pinned build, a pair on two Intel CPU sockets of the older generations is refused before this check, with the `peer
on another Intel CPU socket` line ([two CPU
sockets](#two-cpu-sockets-p2p-works-but-slower-than-copying-through-system-ram)), so for such pairs this line comes only
from older builds.

**Where it was found:** the outside report with five RTX 2080 Ti 22 GB on a four-socket server
([report](../reports/4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md)); explained from the
driver's source.

<a id="nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1"></a>
## NCCL over P2P: reading instead of writing (`NCCL_P2P_READ_ENABLE=1`) was faster on one board, slower on two others

**You see:** P2P works and NCCL goes `via P2P/CUMEM` (or `via P2P/direct pointer` in one process), but large all-reduces
between two cards on CPU lanes run no faster than the cards can write into each other: 8.9 GB/s (busbw) on two RTX 3090s
at PCIe 4.0 x8, where reading across measured about 25 % faster than writing.

**What it means:** this is not a fault. It is a setting that was worth having on one board: with it NCCL has each card
read from the other, which was faster there than writing. It is not a rule for every machine with its cards on CPU
lanes. Two readers set it on such machines and llama.cpp read prompts more slowly on both:

| Machine | Without | With `NCCL_P2P_READ_ENABLE=1` |
|---|---|---|
| Three RTX 3090s on an EPYC 7302, every card at x16 on CPU lanes, over two of the CPU's root complexes ([report](../reports/epyc-7302_supermicro-h12ssl-i_3x-rtx3090.md)) | 2,795 tokens/s | 1,546 (45 % slower) |
| RTX 5070 Ti + RTX 5060 Ti, both at PCIe 5.0 x8 on CPU lanes ([report](../reports/ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md)) | 2,323 tokens/s | 1,970 (15 % slower) |

On the first machine, programs on one card read the other card's memory 5.4 times more slowly than they write to it
wherever the two cards sit on different root complexes.

**What to do**, only as a trial, for two cards in the CPU slots of one board (no chipset or PCIe switch between a
card and the CPU), with your own program timed with it and without it:

```bash
export NCCL_P2P_READ_ENABLE=1
```

The `via` lines then end in `/read` (`via P2P/CUMEM/read`). The NCCL inside PyTorch and vLLM reads the same variable.

**Not through a chipset**: with one card behind the X570's chipset the same variable made large all-reduces 43 % slower
(3.52-3.63 against 6.26-6.32 GB/s), and it applies to every pair of a job, so with a mixed set of cards leave it off (or
compare with your own sizes first: [benchmarks](benchmarks.md#4-nccl-and-nccl-tests)).

**What it gained:** two RTX 3090s on CPU lanes, the same driver load, two runs each:

| | NCCL's default (writes) | `NCCL_P2P_READ_ENABLE=1` |
|---|---|---|
| vLLM 0.34, Qwen2.5-1.5B, [tensor parallel](glossary.md#tensor-parallel-tensor-split-layer-split) 2: prompt tokens/s | 23,555-23,604 | 25,124-25,162 (+6.6 %) |
| the same: generating, 32 streams / one stream | 5,114-5,137 / 262.8-264.1 | 5,156-5,168 / 263.3-266.5 |
| GPT training (PyTorch DDP, 350M / 760M parameters), tokens/s | 20,781-20,868 / 10,318-10,325 | 21,980-22,035 / 10,955-10,956 (+5.7 / +6.1 %) |
| all-reduce 64 / 256 MiB, GB/s (busbw) | 8.86-8.88 / 8.86-8.89 | 10.49-10.52 / 10.54-10.55 |
| all-reduce 1 MiB, µs | 140.7-142.1 | 122.5-123.0 |

Every result checked, answers and weights the same.

**Why it happens:** over PCIe NCCL's P2P transport has the sending GPU write into the receiver's buffer; it lets the
receiver read from the sender's buffer instead only over NVLink (`ncclTopoCheckP2p`, `src/graph/paths.cc`). On this
board reads between two CPU root ports were faster than writes; through the X570's chipset they were much slower.

**Where it was found:** on the three RTX 3090s on an AMD X570 board ([three-cards.md](three-cards.md)), 2026-11-29, NCCL
2.32.6 with the patched driver, [one process per card](glossary.md#one-process-for-all-cards-or-one-process-per-card).
Faster on this one board only (Ryzen 9 5900X); the two readers' results came in December 2026. VRAMShare's
NCCL fork reaches the same on such a pair by choosing to read by itself, only where every pair sits on one host bridge
of an AMD CPU at PCIe 4.0 x8 or better
([its
nccl.md](https://github.com/Cinderella-Man/vramshare/blob/main/docs/nccl.md#with-real-cuda-p2p-too-p2p-for-small-calls-read-mode-for-large-ones)).

## NCCL slower in some starts than in others: the cards were idle when it started

**You see:** the same vLLM or PyTorch run is fast one time and slower the next, with nothing changed. Or NCCL's
all-reduces of 2 KB to 128 KB take up to 2.4 times longer than in another run: on two RTX 3090s over P2P,
18.5 µs at 2 KB instead of 7.9, and 27.9 µs at 32 KB instead of 14.1. Right before such a start,
`nvidia-smi --query-gpu=pcie.link.gen.gpucurrent --format=csv` shows `1` for the cards.

**What it means:** P2P works; NCCL planned for slow slots. When a program starts NCCL, NCCL reads how fast each card's
slot runs at that moment. A GeForce card that has nothing to do runs its slot at the lowest speed, PCIe 1.0, to save
power, and speeds up as soon as data moves. NCCL does not read it again: it plans every later call for the slow
speed, for as long as the program runs. Calls of 2 KB to 128 KB then take a slower path. This is NVIDIA's NCCL as it
is (2.32.6 and 2.32.7 alike), over P2P and through system RAM. It does not happen at every start on idle cards: in a
later test, 54 starts on idle cards all planned for the full speed. What else decides it is not known.

Who is hit: vLLM and PyTorch start NCCL early, often while the cards are still idle. In vLLM through system RAM, one
of two starts generated a single stream 17 % slower (211 against 256 tokens/s). llama.cpp starts NCCL after loading the
model, when the cards are busy, and was not hit.

**What to do:** take an NCCL that reads the slot's full speed. VRAMShare's NCCL fork does, since its release
`v2.32.7-vramshare.2`. Without its own settings it is NVIDIA's NCCL 2.32.7 with this fixed and a few small-call speed-ups;
it uses P2P as NVIDIA's does, and needs nothing else from VRAMShare. On three RTX 3090s over P2P it ran llama.cpp and
GPT training as fast as NVIDIA's NCCL, and the smallest all-reduces 20-25 % quicker. It needs x86_64 Linux with glibc
2.35 or newer (Ubuntu 22.04+, Debian 12+) and the Vulkan loader (`sudo apt install libvulkan1`). Like this guide, it is
experimental.

```bash
R=https://github.com/Cinderella-Man/nccl-vramshare/releases/download/v2.32.7-vramshare.8
A=nccl-vramshare-2.32.7-41ee28f-cuda13.5-x86_64    # Turing and newer, driver 580+; older cards: ...-cuda12.9-x86_64
wget $R/$A.tar.xz $R/SHA256SUMS
sha256sum -c --ignore-missing SHA256SUMS
tar xf $A.tar.xz
export LD_PRELOAD=$PWD/$A/lib/libnccl.so.2          # PyTorch
export VLLM_NCCL_SO_PATH=$LD_PRELOAD                # vLLM: this as well
```

Keep your other NCCL settings (`NCCL_P2P_LEVEL`, `NCCL_P2P_READ_ENABLE`) as they were. Expected, with
`NCCL_DEBUG=INFO`: `NCCL version 2.32.7`, the connections `via P2P` as before, and in a start on idle cards one line
per card like `VRAMShare: GPU 0000:0b:00.0 link at 2.5 GT/s PCIe now (idle), modeled at 16.0 GT/s PCIe (its
maximum)`. If `sha256sum` does not print `OK`, download again. To go back, unset `LD_PRELOAD` and `VLLM_NCCL_SO_PATH`.

**How to check which state a run got**, with any NCCL: `NCCL_DEBUG=INFO NCCL_DEBUG_SUBSYS=TUNING` prints the bandwidth
NCCL assumed for each algorithm. A start on idle cards shows about 0.1 GB/s for Ring; a start on busy cards several
GB/s.

**Where it was found:** on the three RTX 3090s on an AMD X570 board ([three-cards.md](three-cards.md#nccl-and-cards-that-were-idle-at-the-start-2026-12-01)),
2026-12-01, while comparing NCCL builds. The source line: `src/graph/xml.cc` takes a card's link speed from NVML's
current PCIe generation, and the slot's maximum only for devices NVML does not know.

<a id="nccl-fork-the-other-processes-hang-after-one-died"></a>
## NCCL fork: the other processes hang after one died

**You see:** you run VRAMShare's NCCL fork over P2P ([the faster NCCL for RTX 30
cards](procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p)), and one process of a job died (killed, out of memory, a
crash) during an all-reduce. In the others `ncclCommAbort` never returns, so they cannot end. Or the others drop the
dead process and carry on: after `ncclCommShrink(..., NCCL_SHRINK_ABORT)` the call that was waiting never finishes.

**What it means:** the fork's own small-call kernels (the one-shot all-reduces it runs over P2P between two RTX 30
cards, and its INT8 all-reduce if you turned that on) waited for the dead process's data with no way out, and NCCL
waits for its kernels before it lets go of a communicator. NVIDIA's NCCL does not do this.

**What to do:** use the fork's release `v2.32.7-vramshare.8` or newer. Its kernels check NCCL's abort flag as
NVIDIA's own kernels do. With an older release, `NCCL_VRAMSHARE_ONESHOT=0` turns those kernels off.

**How it was found:** a code review, then on two RTX 3090s over P2P, 2026-12-19 and 2026-12-20: one process killed
itself before its 50th all-reduce; the other called `ncclCommAbort` 3 s later. With release `.7` the abort still
waited after 30 s at 16 KiB and 512 KiB (the one-shots) and with the INT8 all-reduce; at 8 MiB (NCCL's own ring) it
returned in 0.5 s. With the fix it returned in 0.5-0.7 s in every case. A second review found that
`ncclCommShrink` with `NCCL_SHRINK_ABORT` stopped waiting before the fork's kernels had noticed: the waiting call never
finished at 16 KiB, 512 KiB and with INT8. With that fixed too, it finished at once after the shrink, and the shrunk
communicator summed right.

<a id="one-process-several-cards-a-cuda-graph-of-hundreds-of-nccl-calls-never-finishes"></a>
## One process, several cards: a CUDA graph of hundreds of NCCL calls never finishes

**You see:** a program that drives several cards from one process (`ncclCommInitAll`, or one rank per card in
threads) records many NCCL calls into one CUDA graph per card. With a few calls it works; with several hundred the
first `cudaGraphLaunch` never returns.

**What it means:** the program launches the first card's graph and only then the second's. A graph of hundreds of
calls fills the first card's queue while its calls wait for the second card, so the launch waits for room that never
comes, and the second card's graph is never launched.

**What to do:** launch each card's graph from its own thread, or run one process per card, as PyTorch and vLLM do:

```cpp
std::vector<std::thread> t;
for (int i = 0; i < nCards; i++)
  t.emplace_back([&, i] { cudaSetDevice(i); cudaGraphLaunch(graph[i], stream[i]); });
for (auto& x : t) x.join();
```

Expected: the graphs finish.

**Cause:** NVIDIA's NCCL does the same, over P2P and through system RAM. On two RTX 3090s, 2026-12-19, with
all-reduces of 64 KiB and the graphs launched from one thread, NVIDIA's NCCL 2.32.6 blocked at 2,000 calls in a graph
and VRAMShare's NCCL fork from 512 to 2,000. When the second graph was launched from another thread, every call
finished with every result right; launched from one thread per card, 2,000 calls never blocked.

<a id="geforce-bar1-resize-refuses-every-card-behind-a-switch-is-the-boot-vga-device"></a>
## geforce-bar1-resize refuses every card behind a switch: `is the boot VGA device`

**You see:** with your cards behind one PCIe switch, the memory windows stay small after a reboot, and the journal of
`geforce-bar1-resize` (its `gbr_layout` part) refuses with `is the boot VGA device`. No card behind the switch grows,
only the one that shows the boot screen is named.

**What it means:** `gbr_layout` will not move anything below a root port that holds the card the firmware draws its
boot screen on. Behind a switch, every card shares that one root port, so one display card stops all of them. A
[root port](glossary.md#root-port-host-bridge-socket) is where a slot enters the CPU.

**What to do:** give the boot screen to something outside the switch: the CPU's own graphics, or a small card in
another slot. Then reboot and check the windows again. The reporter's machine had no screen at all, and they removed
the check from `gbr_layout` instead, after `geforce-bar1-resize check` said `firmware framebuffer: none found in its
BARs`. A pull request upstream
([noon-at-cgn/geforce-bar1-resize#6](https://github.com/noon-at-cgn/geforce-bar1-resize/pull/6)) proposes that change;
until it is in the pinned version, do not edit the module unless that check says the same on your machine.

**Why it happens:** the check protects the screen the firmware set up, which lives in the boot card's memory window.
Moving that window while the screen uses it can crash the console. It refuses for every device below the root port,
not only for the boot card.

**Where it was found:** an outside report, four RTX 3090s on a PEX88096 switch
([the report](../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md)); not
reproduced here: no machine here has a switch.

<a id="geforce-bar1-resize-refuses-a-switch-port-is-runtime-suspended-or-is-in-d3"></a>
## geforce-bar1-resize refuses a switch port: `is runtime-suspended` or `is in D3`

**You see:** with your cards behind a PCIe switch, the journal of `geforce-bar1-resize` refuses a port of the switch
with `is runtime-suspended (or suspending)`, `is in D3` or `config space reads all ones`, and the windows stay small.

**What it means:** the switch's empty ports went to sleep a few seconds after boot, before the resize ran, and
`gbr_layout` will not move windows through a sleeping bridge.

**What to do:** keep every port below the switch awake until the resize has run. The reporter added a drop-in for the
resize service; put your root port and the switch's upstream port into the path (both show in `lspci -tv`):

```ini
# /etc/systemd/system/geforce-bar1-resize.service.d/10-wake-switch.conf
[Service]
ExecStartPre=-/bin/sh -c 'for d in /sys/bus/pci/devices/*; do case "$(readlink -f "$d")" in */<root-port>/<switch-upstream>/*) echo on > "$d/power/control" 2>/dev/null ;; esac; done'
```

Then `sudo systemctl daemon-reload`, reboot, and check the windows (procedure step 4b).

**Why it happens:** Linux lets a PCIe port with no device behind it sleep (`power/control` = `auto`). A switch has
many such ports.

**Where it was found:** the same outside report
([the report](../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md)); not
reproduced here.

<a id="one-pair-runs-at-half-the-speed-of-the-others"></a>
## One pair runs at half the speed of the others

**You see:** the integrity test passes, `nvidia-smi topo -p2p r` says `OK` everywhere, but the pairs with one card copy
at about half the speed of the rest (13.2 against 26.4 GB/s in the report).

**What it means:** that card's link came up with half its lanes: PCIe x8 instead of x16. Nothing in the tools flags
it; the data still arrives.

**What to do:** check each card's link width, then reseat the card or its riser, and check again:

```bash
nvidia-smi --query-gpu=index,pcie.link.width.current,pcie.link.width.max --format=csv
```

Expected: the same `current` as `max` on every card, while the card is busy (an idle card may lower its link speed,
not its width). A width that changes from one seating to the next is a contact problem, not a setting.

**Why it happens:** a riser or card not pushed fully home connects only some of its lanes, and PCIe trains the link
at the width that works.

**Where it was found:** the same outside report
([the report](../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md)). On my test rig an RTX 3090
in the B550's x4 chipset slot came up at x2 (`LnkSta: ... Width x2 (downgraded)`) after the cards had been moved;
a reseat gave it x4 again, and the integrity test then ran at the slot's full 3.3 GB/s
([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)). Compare the width with
the slot's wiring in the board's manual, not with `LnkCap` or `pcie.link.width.max`, which are the card's own
maximum: in a x4 slot `current` 4 with `max` 16 is right.

<a id="the-integrity-test-fails-at-the-very-end-and-the-card-is-gone"></a>
## The integrity test fails at the very end, and the card is gone

**You see:** `p2p-check.sh --integrity` fails near its last case (263 of 264 in the report) with `cudaErrorLaunchFailure
(unspecified launch failure)`, the kernel log shows `Xid 154`, and afterwards `nvidia-smi` cannot reach that card
(`Unable to determine the device handle for GPU...: Unknown Error`).

**What it means:** most likely the card overheated. The test runs the cards hard for a long time, and a card with a
cooling fault fails at the end, where the heat has built up. It looks the same as a driver fault in the test's output.

**What to do:** reboot, then watch the card's temperature during the next run (`nvidia-smi -l 2`). Above about 90 °C,
fix the cooling first: fans, pump, airflow. Then run the test on that pair again.

**Why it happens:** at its slowdown temperature the card throttles, and past it the GPU resets itself. The driver
then loses the card until the next reboot.

**Where it was found:** the same outside report: a liquid-cooled RTX 3090 whose pump had stopped, at 95 °C
([the report](../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md)). After
the pump was fixed, the pair passed.

## Vulkan finds no NVIDIA card on a machine with no desktop

**You see:** `p2p_iomem` (route 2 of [mixing generations](mixed-generations.md)) finds no NVIDIA card, or the Vulkan
loader says `vk_icdNegotiateLoaderICDInterfaceVersion` returned `VK_ERROR_INITIALIZATION_FAILED`. The machine runs
without a desktop.

**What it means:** NVIDIA's Vulkan driver needs `libegl1`. A desktop brings it along; NVIDIA's `libnvidia-gl` package
does not, so a machine without a desktop may lack it.

**What to do:**

```bash
sudo apt install libegl1
```

Expected: `p2p_iomem` finds the NVIDIA cards.

**Where it was found:** an RTX 3090 Ti on Ubuntu 26.04 with driver 620 and no desktop, 2026-12-11: NVIDIA's Vulkan
driver failed until `libegl1` was installed; `libnvidia-gl-620` does not pull it in (a reader's report, in
[VRAMShare's results](https://github.com/Cinderella-Man/vramshare/blob/main/reports/ryzen9-9950x_am5_radeon-ai-pro-r9700_rtx3090ti.md)).

## P2P copies at 1.7 GB/s where the slot carries 13: a card that sat idle

**You see:** P2P copies into or out of a card run far slower than the slot allows, and the speed changes from run to
run: on a PCIe 4.0 x8 slot 1.7 GB/s, sometimes 3.4 or 6.9, other times 13. The integrity test still passes. While the
copy runs, the card that was idle shows `P8` and link generation `1`:

```bash
nvidia-smi --query-gpu=index,pstate,pcie.link.gen.current --format=csv
```

**What it means:** a GeForce card that has had nothing to do for some seconds drops to its lowest power state, and its
PCIe link drops with it: generation 1 in `P8`, generation 2 in `P5`. Another card's P2P copies into or out of its memory
do not count as work for it, so it stays down for the whole copy. A program that keeps the card busy keeps it up. An
open CUDA context holds the card up for about 18 seconds after its last work, no longer. Each link generation is half
the next: on an x8 slot about 1.7, 3.4, 6.9 and 13.2 GB/s. A benchmark that starts on an idle card can show this.

**What to do:** hold the memory clock up on the card that has nothing else to do, while the job runs, then let it go
(`1` is the card's number in `nvidia-smi`):

```bash
sudo nvidia-smi -i 1 -lmc 9751,9751
# ... the job ...
sudo nvidia-smi -i 1 -rmc
```

Take the top `Memory` value of `nvidia-smi -i 1 -q -d SUPPORTED_CLOCKS`. Expected: the query above shows `P0` and the
slot's link generation (4 on PCIe 4.0) during the copy, and the copy runs at full speed. It costs power while held: an
idle RTX 3090 drew 100 W with its memory clock at the top (9751 MHz) against 10 W asleep; one step down (5001 MHz) it
kept full speed at 73 W (`P3`). Locking only the graphics clock (`-lgc`) is not enough: the card goes to `P5` and
generation 2. A driver reload or a reboot drops the lock.

**Where it was found:** RTX 3090s on PCIe 4.0 x8 slots (the two CPU-lane cards of the three-card machine) with this
guide's patched driver 620, 2026-12-11:
`cudaMemcpyPeer` into a card idle for 30 seconds at 1.68 GB/s each way (`P8`, generation 1), 13.2 with that card's
memory clock locked at 5001 MHz; into a card idle for only 5 seconds 13.2 (its CUDA context still held it up). Every
byte right in every run.

## CUDA 12 on Ubuntu 26.04: `unsupported GNU version` or `exception specification is incompatible`

**You see:** building for a Tesla V100, a GTX 10 or an older card with CUDA 12.9 (CUDA 13 dropped those cards) on
Ubuntu 26.04 stops with `#error -- unsupported GNU version! gcc versions later than 14 are not supported`. Once that is
past, it stops again with `error: exception specification is incompatible with that of previous function "cospi"`
(also `cospif`, `sinpi`, `sinpif`, `rsqrt`, `rsqrtf`), in `/usr/include/x86_64-linux-gnu/bits/mathcalls.h`.

**What it means:** CUDA 12.9 is older than Ubuntu 26.04's compiler (gcc 15) and C library (glibc 2.43).

**What to do:** build CUDA's part with gcc 13, which Ubuntu 26.04 has (`sudo apt install g++-13`):

```bash
export NVCC_CCBIN=/usr/bin/g++-13
```

For CMake projects add `-DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++-13`. For the second error, mark those six functions
in CUDA's own header as the C library does, after a backup:

```bash
f=/usr/local/cuda-12.9/targets/x86_64-linux/include/crt/math_functions.h
sudo cp $f $f.orig
sudo sed -i -E 's/^(extern __DEVICE_FUNCTIONS_DECL__ __device_builtin__ (double|float) +(sinpi|sinpif|cospi|cospif|rsqrt|rsqrtf)\((double|float) x\));/\1 noexcept (true);/' $f
grep -c 'noexcept (true);' $f
```

Expected: `6`. The build then goes through (found building llama.cpp for a GTX 1070 Ti on the test rig).

<a id="driver-options-do-nothing-after-a-reboot"></a>
## The driver options in `/etc/modprobe.d` do nothing after a reboot

**You see:** you wrote the driver's options into a file in `/etc/modprobe.d/` and rebooted, but nothing changed.
`nvidia-smi topo -p2p r` still shows `GNS`, and the driver's own list of the options it read is empty:

```bash
grep Registry /proc/driver/nvidia/params
```

prints `RegistryDwords: ""`, although the file is right.

**What it means:** the driver loaded from the initramfs, the small image the kernel starts from before the root file
system. The initramfs carries its own copy of `/etc/modprobe.d`, made when it was last built, and that copy does not
have your file.

**What to do:** on NVIDIA's own driver (the RTX 50 path), rebuild the initramfs, then reboot:

```bash
sudo update-initramfs -u -k "$(uname -r)"
```

Then run the `grep` again. Expected: your options, such as
`RegistryDwords: "ForceP2P=0x11;RMForceP2PType=1;RMPcieP2PType=1"`. Rebuild it again after every later change to the
file.

With this guide's patched driver, take the NVIDIA driver out of the initramfs instead
([procedure step 16a](procedure.md#16a-keep-the-nvidia-driver-out-of-the-initramfs)): the patched driver has to load
from the root file system.

**Why it happens:** on some installs the NVIDIA driver is copied into the initramfs, so it loads from there early in
boot, with the options of that copy. To see whether yours carries it:

```bash
sudo lsinitramfs /boot/initrd.img-$(uname -r) | grep -E '(^|/)nvidia(-drm|-modeset|-uvm|-peermem)?\.ko' || echo none
```

It prints the NVIDIA modules, or `none`.

**Where it was found:** an outside report by csotherden, two RTX 5090s on Ubuntu 22.04 with NVIDIA's own 615.71.09
(open modules, DKMS) ([the report](../reports/threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md)). The options took effect after
`update-initramfs` and another reboot. A fresh Ubuntu 26.04 puts the driver into the initramfs too
([step 16a](procedure.md#16a-keep-the-nvidia-driver-out-of-the-initramfs)).

<a id="a-build-or-vllms-first-start-picks-ubuntus-older-cuda-124"></a>
## A build or vLLM's first start picks Ubuntu's older CUDA 12.4

**You see:** one of these, on a machine with CUDA 13.5 from [step 5](procedure.md#5-cuda-toolkit-135):

- vLLM's first start stops with `RuntimeError: Engine core initialization failed`. Further up its log, FlashInfer's
  build of its `sampling` code runs `/usr/bin/nvcc` and fails with `nvcc fatal   : Unknown option
  '--compress-mode=size'`.
- CMake stops while it checks the CUDA compiler: `ptxas fatal : Value 'sm_52' is not defined for option 'gpu-name'`,
  with `Compiler: /usr/bin/nvcc`.
- Or the build goes through, but `ldd` shows the program using `libcudart.so.12` and `libcublas.so.12` from
  `/usr/lib/x86_64-linux-gnu`, where CUDA 13.5's are `.so.13` in `/usr/local/cuda-13.5`.

**What it means:** Ubuntu's own `nvidia-cuda-toolkit` package (CUDA 12.4) is installed beside CUDA 13.5. Its `nvcc`
sits in `/usr/bin` and its libraries in the system's library folder, where builds look first. To check:

```bash
dpkg -l nvidia-cuda-toolkit | grep -E '^(ii|hi)'; /usr/bin/nvcc --version | tail -1
```

**What to do:** point everything at CUDA 13.5. For vLLM, in the shell that starts it:

```bash
export CUDA_HOME=/usr/local/cuda-13.5 PATH=/usr/local/cuda-13.5/bin:$PATH
```

For a CMake build (llama.cpp, Strata), start from an empty build folder and add both of these:

```bash
-DCUDAToolkit_ROOT=/usr/local/cuda-13.5 -DCMAKE_CUDA_COMPILER=/usr/local/cuda-13.5/bin/nvcc
```

Check: `ldd` on the program, or on `libggml-cuda.so` for llama.cpp, lists `libcudart.so.13`. Or remove Ubuntu's 12.4
if nothing else needs it: `sudo apt remove nvidia-cuda-toolkit`.

**Over SSH, or under `sudo`:** step 5's line in `~/.bashrc` puts CUDA 13.5 first only in a terminal you type in.
Commands sent one at a time over SSH (an AI agent on another computer) skip `~/.bashrc`: Ubuntu's copy stops at its
top for them. `sudo` sets a `PATH` of its own. In both, plain `nvcc` is Ubuntu's 12.4 again. Put
`export PATH=/usr/local/cuda/bin:$PATH;` in front of each SSH command. The integrity test's build under `sudo` looks
in `/usr/local/cuda` by itself and takes the newest toolkit the driver runs; `NVCC=/path/to/nvcc` names another.

**Where it was found:** on the test rig, building llama.cpp and Strata and starting vLLM 0.34.0 for the
[RTX 3060 + RTX 3090 report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md). The
integrity test's own build took the older `nvcc` too (its output says `runtime 12040`) and ran right. An AI agent
setting up the same machine over SSH met both cases: `nvcc` over SSH, and the integrity test's build under `sudo`
(`Build cuda_12.4... (/usr/bin/nvcc)`, with four harmless `nvlink warning : Skipping incompatible '.../libdl.a'`
lines).

<a id="step-3-apt-stops-nvidia-kernel-common-620-conflicts-nvidia-kernel-common"></a>
## Step 3: apt stops, `nvidia-kernel-common-620 Conflicts nvidia-kernel-common`

**You see:** `sudo apt install -y nvidia-driver-620-open` (procedure step 3) stops with:

```
E: Unable to satisfy dependencies. Reached two conflicting assignments:
...
nvidia-kernel-common-620:amd64 Conflicts nvidia-kernel-common [selected nvidia-kernel-common-580:amd64=580.178.04-...]
```

(with `580` or the number of another driver branch).

**What it means:** another driver is installed and its packages are held (`apt-mark showhold` lists them). apt does
not replace a held package, and the 620 packages cannot sit beside the old ones.

**What to do:** release the old packages, then install 620 and remove them in one command, looking first with
`apt-get -s`: [procedure step 3, "Coming from another driver
branch"](procedure.md#coming-from-another-driver-branch-580-595-). From this guide's earlier 615.71.09 setup, with its
boot install: [step 17](procedure.md#from-61571-09-to-62073-04).

Release them with a pattern that takes held packages: `dpkg -l` marks them `hi`, not `ii`, so
`awk '/^ii/ && ...'` finds none of them and the next install stops the same way. The procedure's line takes both.

**Where it was found:** an AI agent following `SETUP-WITH-AI.md` on my test rig, which ran NVIDIA's closed 580.178.04
with its 21 packages held ([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)).

<a id="nccl-hangs-at-the-first-exchange-with-nccl_p2p_use_cuda_memcpy1"></a>
## NCCL hangs at the first exchange with `NCCL_P2P_USE_CUDA_MEMCPY=1`

**You see:** with `NCCL_P2P_USE_CUDA_MEMCPY=1` set, NCCL's log shows `via P2P/CUMEM/CE`, and then nothing more: the
program never finishes its first exchange between the cards. `nvidia-smi` shows both cards at 100 % use while drawing
little power, and the kernel log has no `Xid` or other line.

**What it means:** the setting makes NCCL move data between the cards with the copy engines instead of its own GPU code.
On my RTX 3060 + RTX 3090 with the chip shim the first all-reduce never finished, and nothing moved for half an hour.
The cards are not damaged: they spin, waiting.

**What to do:** stop the program (`kill` its process; the cards come free), and unset the variable:

```bash
unset NCCL_P2P_USE_CUDA_MEMCPY
```

Expected: the log shows `via P2P/direct pointer` (or `via P2P/CUMEM` with one process per card) and the program runs.
NCCL's default ran in every other run on this pair.

**Why it happens:** not known yet. The program's main thread waited inside the CUDA library, and NCCL's helper thread
kept polling for work that never completed. CUDA's own copies between the same two cards, which also use the copy
engines, passed the integrity test. Whether it is the shim, the chipset link or this NCCL mode on any GeForce pair is
not tested; I ran it once.

**Where it was found:** llama.cpp `ce8635e` with NCCL 2.32.6, tensor split, on my test rig with an RTX 3060 on CPU lanes
and an RTX 3090 behind a B550 chipset, the patched driver at every boot
([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md#which-split-for-which-job)).

## A Maxwell card (Tesla M40): NCCL stops at the start

**You see:** a program that uses NCCL (PyTorch with the `nccl` backend, nccl-tests) on a Maxwell card such as a Tesla
M40 stops before its first exchange: `Cuda failure 'operation not supported'`; with `NCCL_DEBUG=INFO`, `init.cc:519
NCCL WARN Cuda failure 'operation not supported'`. With NVIDIA's NCCL 2.32 (the `nvidia-nccl-cu12` package), or any
NCCL built without Maxwell code, it gets further and stops at the first exchange: `Cuda failure 'named symbol not
found'` from `ncclLaunchKernel`.

**What it means:** two things keep NCCL off the card. NCCL 2.23 to 2.31 (PyTorch 2.14 ships 2.29.3) set up a CUDA
memory pool when they start, and a Tesla M40 has none (its driver reports `MEMORY_POOLS_SUPPORTED = 0`); NCCL 2.32.3
and later check first and do without. And NVIDIA's own builds of NCCL carry code for Pascal and newer cards only.

**What to do:** build NCCL 2.32.3 or newer for your cards with a CUDA 12 toolkit. The CUDA 13.5 of
[the benchmarks](benchmarks.md) no longer builds for Maxwell. Your cards' numbers (`5.2` for a Tesla M40, `6.0` for a
Tesla P100):

```bash
nvidia-smi --query-gpu=name,compute_cap --format=csv
```

One `-gencode` for each number, here a Tesla M40 and a Tesla P100, with NVIDIA's CUDA 12.9 in `/usr/local/cuda-12.9`:

```bash
git clone --depth 1 -b v2.32.7-1 https://github.com/NVIDIA/nccl.git ~/nccl-maxwell
cd ~/nccl-maxwell
make -j8 src.build CUDA_HOME=/usr/local/cuda-12.9 \
  NVCC_GENCODE="-gencode=arch=compute_52,code=sm_52 -gencode=arch=compute_60,code=sm_60"
```

With Ubuntu's CUDA package (`nvidia-cuda-toolkit`, 12.4) instead, use `CUDA_HOME=/usr
CUDA_LIB=/usr/lib/x86_64-linux-gnu NVCC=/usr/bin/nvcc`: for this build its age does not matter. Then start every
process of the job with the new library loaded first:

```bash
LD_PRELOAD=~/nccl-maxwell/build/lib/libnccl.so.2 python3 train.py
```

Expected, with `NCCL_DEBUG=INFO`: `NCCL version 2.32.7` and `CUDA memory pools are not supported on device 0; using
synchronous allocations`, then the program runs. `torch.cuda.nccl.version()` keeps printing the version PyTorch was
built with.

**Why it happens:** the memory pool came into NCCL's start-up in 2.23 without a check for cards that lack it; 2.32.3
added the check. NCCL's default build targets start at Pascal (sm_60), so its prebuilt libraries skip Maxwell.

**Where it was found:** a Tesla M40 24GB beside a Tesla P100 on a reader's machine lent to me (NVIDIA 580.196.07,
PyTorch 2.14.1+cu126), 2026-12-18 ([the report, in VRAMShare's repository](https://github.com/Cinderella-Man/vramshare/blob/main/reports/ryzen5-5500_msi-x470-gaming-plus_arc-b580_tesla-p100_tesla-m40-24gb-chipset.md)). The bundled NCCL 2.29.3 stopped
at `init.cc:519`, the line that creates the memory pool; NVIDIA's 2.32.7 got past it and stopped at the first
all-reduce. NCCL v2.32.7-1 built for sm_52 alone (Ubuntu's CUDA 12.4, 282 s on 12 threads) ran on the M40, with
NVIDIA's 2.32.7 in the Tesla P100's process: a 64 MiB all-reduce came out right, and a small DDP job left the weights
identical on both cards. One build for both cards (two `-gencode`s) and CUDA 12.9 were not tried. CUDA P2P between
the two Teslas was not on offer there (`nvidia-smi topo -p2p r`: `NS`), so NCCL went through system RAM.

## A card locks under long P2P transfers: `TLB invalidation failed`, then `GPU is probably locked`

**You see:** a program that sends a lot between the cards stops with `CUDA error: unspecified launch failure`, at
whatever call comes next (an all-reduce, a matrix multiply, a copy). The kernel log (`sudo dmesg`) shows, in this
order:

```
NVRM: kgmmuInvalidateTlb_GM107: TLB invalidation failed waiting for prior invalidate (status=0x0000000f), ...
NVRM: GPU0 dmaFreeMapping_GM107: error updating VA space.
NVRM: _nvGpuOpsDynBar1Destroy: METHOD3: GPU0 lock acquire failed (0x26); leaking BAR1 range of peer window ...
NVRM: kwdtWatchdog_IMPL: RC watchdog: GPU is probably locked!  Notify Timeout Seconds: 7
```

The card stays gone until the next reboot.

**What it means:** one card stopped answering in the middle of P2P traffic, while the driver was changing its memory
mappings. It was reported on one machine so far: six RTX 2080 Ti 22 GB (Turing) behind a PCIe switch, on this guide's
patched driver 620.73.04, with llama.cpp sending large batches between all six. Smaller batches ran for hours.

**What to do:**

1. Reboot. Nothing else brings the card back: the driver's state stays broken.
2. Make each exchange smaller. In llama.cpp, lower the micro-batch: `-ub 768` ran stable where `-ub 1024` locked.
3. Or send everything through system RAM with `NCCL_P2P_DISABLE=1`: stable at `-ub 1024`, but generation was 24 %
   slower there. Do not mix the two: `NCCL_P2P_LEVEL=nvl` (P2P over NVLink bridges only, system RAM between the
   pairs) locked even at `-ub 768`.
4. With Turing cards on driver 620.73.04, run the [integrity test](glossary.md#integrity-test) on your pairs before
   long jobs. Turing was verified on 615.71.09 ([turing.md](turing.md)).

**Why it happens:** not known yet. The lines come from the driver's code that updates a card's memory mappings and
drops the windows other cards use; once the card hangs, that clean-up cannot get its lock and leaks the windows.
NCCL's settings (protocol, buffer size, `NCCL_CUMEM_ENABLE=0`) changed when it happened, not whether. Whether it
comes from Turing, from driver 620, from six cards behind one switch or from the NVLink bridges is not tested.

**Where it was found:** an outside report ([the report](../reports/xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064.md), [issue 12](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/12)).

