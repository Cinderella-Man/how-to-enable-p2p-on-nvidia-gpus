<a id="procedure-p2p-on-geforce-rtx-3090s-with-ubuntu-2604"></a>
# Step by step: your GeForce cards copy straight into each other's memory (P2P, Ubuntu 26.04)

- **What you get:** one card copies directly into the other's memory, from slot to slot, without
  [the detour through system RAM](glossary.md#the-detour-through-system-ram). That is
  [P2P](glossary.md#p2p-peer-to-peer-peer-access) (peer-to-peer) in [CUDA](glossary.md#cuda-and-vulkan), which
  PyTorch, vLLM and llama.cpp run on. The page goes step by step from a fresh Ubuntu 26.04 install to two RTX 3090s
  that do this, with a check after each step, and ends with how your programs use it.
- **Who it is for:** with two or more RTX 30 cards (RTX 3080, 3080 Ti, 3090 or 3090 Ti), follow it straight through.
  With RTX 20 or GTX 16 cards (the Turing [generation](glossary.md#card-generations)), with one of those beside an
  RTX 30 card (two generations), or with three or more cards, follow the same steps and open the boxes marked for
  them. With GTX 10 cards (Pascal) or Tesla V100s (Volta), go to [pascal-and-volta.md](pascal-and-volta.md) instead.
  With a GTX 10 card or a Tesla V100 beside a card of another generation, or two cards on an Intel Core CPU
  ([intel.md](intel.md)), see [When P2P is not possible: VRAMShare](../README.md#when-p2p-is-not-possible-vramshare).
- **What you need first:** a board that carries the traffic between the two slots, the BIOS settings of step 1,
  Ubuntu 26.04, and a second machine to work from over SSH. The full list: [What you need](#what-you-need).
- **What it costs:** several reboots (steps 2, 3, 4, 4b and 16), and step 12 stops the desktop. Step 13 is a
  [trial load](glossary.md#trial-load-boot-install): nothing is installed, and a reboot returns to the
  [stock driver](glossary.md#stock-driver-patched-driver). Step 18 goes back to stock after the install. The risk:
  this loads a patched kernel driver, which can hang the machine or corrupt GPU memory
  ([disclaimer](../README.md#disclaimer)). Step 14 checks every copy on your own cards before step 16 installs the
  driver for every boot.

**Is this page the one for your cards?** Let the machine answer, before you start and whenever you want to see what is
left. [`which-setup.py`](../tools/which-setup.py) names the setup that fits: this procedure, the Turing or
two-generation pages, NVIDIA's own driver for Pascal and Volta cards (GTX 10, Tesla P40, Tesla V100), or VRAMShare
where P2P is not possible. Python 3 is all it needs, and it changes nothing:

```bash
curl -fsSO https://raw.githubusercontent.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/v2026.12.20.2/tools/which-setup.py && python3 which-setup.py
```

- **What it prints:** the setup for each pair, then its steps, each marked done or to do. For what is left it prints
  Ubuntu's commands, to run yourself.
- **What it reads:** each card's generation and where it sits (on
  [CPU lanes](glossary.md#cpu-slot-cpu-lanes-chipset-slot), behind the chipset, behind a switch), its memory window
  ([BAR1](glossary.md#bar1-the-memory-window)), the [IOMMU](glossary.md#iommu-passthrough-iommupt) that can block
  traffic between cards, the driver, whether CUDA offers P2P between each pair now, and whether VRAMShare's option is
  loaded, by hand or at every boot.
- **What it checks against your cards:** cards the driver does not run (a Tesla V100 under the
  [open modules](glossary.md#closed-driver-open-kernel-modules)), the driver branch (the closed
  [580](glossary.md#driver-580-595-615) for Volta, Pascal and Maxwell: a Tesla V100, GTX 10 cards and older), every
  CUDA toolkit installed (CUDA 13 cannot build for those cards) and PyTorch. Give it `--python <venv>/bin/python` to
  check that PyTorch has kernels for every card.
- `python3 which-setup.py --test` also copies 64 MiB each way between every pair CUDA offers P2P for and checks every
  byte: CUDA saying `OK` does not prove the data arrives ([`OK` is not proof](compatibility.md#ok-is-not-proof)).

Run everything below over **SSH** from another machine. Step 12 stops the desktop, because the GPUs must be idle while
the modules are swapped. How each step was verified: [results](results/README.md#status-of-each-step).

## The procedure in short

The whole procedure in nine lines, for RTX 30 cards (GA102), each line with the numbered steps it stands for. Turing
cards, two generations and three or more cards follow the same steps, with the boxes marked for them. GTX 10 cards
(Pascal) and Tesla V100s (Volta) use NVIDIA's stock driver instead: [pascal-and-volta.md](pascal-and-volta.md).

1. BIOS ([procedure step 1](#1-bios)): **Above 4G Decoding on** (without it no BAR1 above 256 MB, so
   no P2P), [Resizable BAR](glossary.md#resizable-bar-above-4g-decoding) (*Re-Size BAR Support*) on if the BIOS has
   it, [Secure Boot](glossary.md#secure-boot-mok) off. BAR1 must be at least VRAM, the card's
   [video memory](glossary.md#vram-video-memory): a card left at 256 MB (no Resizable BAR in the BIOS or in its vBIOS,
   the card's own firmware) gets its window from [geforce-bar1-resize](glossary.md#geforce-bar1-resize) at every
   boot, without flashing ([procedure step 4b](#4b-a-bar1-at-least-as-large-as-each-cards-memory)).
2. Ubuntu 26.04, then **`nvidia-driver-620-open`** (version 620.73.04). Hold the 620 packages. (Steps 2 and 3.)
   Already on this guide's earlier 615.71.09 install: [step 17](#from-61571-09-to-62073-04) has the way up. Another
   driver held (NVIDIA's closed 580, for example): [step 3](#coming-from-another-driver-branch-580-595-) replaces it.
3. Kernel command line `iommu=pt` (IOMMU passthrough; Intel: `intel_iommu=on iommu=pt`). CUDA Toolkit 13.5
   (`cuda-toolkit-13-5` only). (Steps 4 and 5.)
4. Clone the fork (pinned to `35e997e`), install `pahole`, run `make modules`. (Steps 7 to 10.)
5. Set `RMForceStaticBar1=0` for each card in modprobe.d. Set the card addresses and build path in
   `contrib/config.sh`. (Step 11.)
6. **Disable the `remove` rules in udev's `71-nvidia.rules` and mask `nvidia-persistenced`.** Otherwise udev, the
   service that loads drivers when devices appear, puts the stock driver back right after the swap. (Step 12.)
7. Stop the desktop, run `p2p-load.sh`, run `p2p-check.sh --integrity`. The result must be `ALL PASS`. (Steps 12c, 13
   and 14.)
8. Keep the NVIDIA driver out of the initramfs, the small image the machine boots from (needed on a fresh 26.04
   install). A card that needs the opt-in (every card that is not GA102, such as an RTX 3060): `p2p-enable.sh` for
   it. Put the udev rules and `nvidia-persistenced` back to default (they are only needed for the swap). Then
   run `p2p-install.sh` and reboot, so the patched modules load at every boot. (Step 16.)
9. VRAMShare too ([memory sharing](glossary.md#memory-sharing-vramshare), the
   [NCCL fork](glossary.md#nccl-fork)'s VRAMShare transport)? Put its `nvidia-drm` change into this build
   before line 8 here, and give the programs that use it the `render` group
   ([procedure step 16c](#16c-vramshare-too-one-build-one-install)).

## What you need

- Two or more GeForce cards that run on NVIDIA's open driver. This page is written for the GA102 chip: RTX 3080,
  3080 Ti, 3090 and 3090 Ti. It was tested with two RTX 3090s and with an RTX 3080 12 GB + RTX 3080 10 GB (a mixed pair
  works).
  - **RTX 20 and GTX 16 cards (Turing)** follow this page too; the boxes marked *Turing* add what they need (steps 4b,
    14, 15 and 16). Background and results: [turing.md](turing.md).
  - **Two generations** (an RTX 20 or GTX 16 card with an RTX 30 one: a Turing card with an Ampere one): this page,
    plus the boxes marked *Two generations* in steps 14 and 15. Background, and a second route without CUDA peer
    access: [mixed-generations.md](mixed-generations.md).
  - **Three or more cards**: the commands below take every card. Step 15 has the one setting they need for
    [NCCL](glossary.md#nccl), NVIDIA's library for moving data between cards. Results:
    [three-cards.md](three-cards.md).
  - Other Ampere chips (the other RTX 30 cards) and RTX 40 cards are opt-in upstream; see its README. The RTX 3060
    passed in readers' reports on both of its chips (GA106, GA104), and a GA106 with a GA104 through the shim of
    [step T5](#t5-cuda-and-the-integrity-test) ([compatibility](compatibility.md#which-path-in-detail)). On my test
    rig an RTX 3060 passed with an RTX 3090, through the same shim, also at every boot. The opt-in is
    `RMDynBar1P2PEnable=1` for each card: `P2P_ENABLE=1` in step 13 writes it for the trial load, and `p2p-enable.sh`
    for every boot ([step 16](#cards-that-need-the-opt-in)).
  - GTX 10 (Pascal), Tesla V100 (Volta) and older cards cannot use the patched driver: the open
    [kernel modules](glossary.md#kernel-module-nvidia-drm), the pieces of the driver that the kernel loads, do not run
    on them. What works for them with NVIDIA's stock driver: [pascal-and-volta.md](pascal-and-volta.md).
- A board that carries the traffic between the two [PCIe slots](glossary.md#pcie-slot-lanes-x4-x8-x16). Both cards on
  CPU lanes is best. A chipset slot works with limits. Cards behind a mining board's PCIe switches do not get P2P.
  What is known per board: [boards.md](boards.md).
- Each card's BAR1 at least as large as its VRAM (32 GiB for a 24 GiB RTX 3090, 16 GiB for a 10 or 12 GB RTX 3080):
  from Resizable BAR in the BIOS, or, where the BIOS has no such option or the card's vBIOS stops at 256 MB, from
  geforce-bar1-resize at every boot, without flashing anything
  ([step 4b](#4b-a-bar1-at-least-as-large-as-each-cards-memory)).
  Either way **Above 4G Decoding** must be on in the BIOS ([step 1](#1-bios)): without it no BAR1 can be larger than
  256 MB, and P2P cannot work.
- Secure Boot **off**. The modules you build here are unsigned.
- Ubuntu 26.04 with the `nvidia-driver-620-open` package: version **620.73.04** exactly. Any other driver version
  will not work with this patch set.
- A second machine to work from over SSH: step 12 stops the desktop.

---

## 1. BIOS

This step lets each card get a memory window as large as its memory, and lets the kernel load the modules you build.
The names differ between board makers; the test rig's MSI names are given where they differ.

- **Above 4G Decoding: on. Without it P2P cannot work.** (MSI: *Above 4G memory/Crypto Currency mining*; ASUS,
  Gigabyte and ASRock: *Above 4G Decoding*.) It lets the firmware place memory windows above 4 GB. Without it no card
  gets a BAR1 larger than 256 MB. Neither Resizable BAR nor geforce-bar1-resize
  ([step 4b](#4b-a-bar1-at-least-as-large-as-each-cards-memory)) can enlarge it: the resize fails with
  `No space left on device`. A card with a large window of its own, such as a Tesla V100 (32 GB), cannot get its
  window at all. **Check it again after changing Resizable BAR:** on the test rig's MSI B550,
  the boot after Re-Size BAR Support was switched off never reached the network, and the machine came up normally once
  Above 4G memory was enabled again.
- **Resizable BAR: on, if the BIOS has it.** (MSI, ASUS, Gigabyte: *Re-Size BAR Support*; on ASRock's AMD boards also
  *C.A.M. (Clever Access Memory)*.) It gives each card the largest window its vBIOS offers. It needs UEFI boot (CSM
  off). If the BIOS has no such option, or the card's vBIOS offers only 256 MB,
  [step 4b](#4b-a-bar1-at-least-as-large-as-each-cards-memory) does the same job without it.
- **CSM (Compatibility Support Module): off** if you use Resizable BAR from the BIOS. geforce-bar1-resize (step 4b)
  works either way: an outside report booted in legacy mode
  ([the report](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md)).
- **IOMMU / AMD-Vi (or VT-d): on or auto.** Step 4 puts it in passthrough mode; without passthrough, peer copies can be
  lost without any error.
- **Secure Boot: off.** The modules you build here are unsigned, and with Secure Boot on the kernel refuses to load
  them. The other way is to sign them with a key the machine trusts, a MOK, as two outside reports did.
- **A [bifurcation splitter](glossary.md#riser-oculink-bifurcation-splitter)** (several cards in one x16 slot): set
  that slot's lane split first (MSI: *PCI_E1 Lanes Configuration*, for example x4x4x4x4) and its speed (MSI: *PCI_E1
  Gen Switch*, Gen3 for a Gen 3 splitter). With the defaults the board finds no card behind it
  ([boards.md](boards.md)).

Check after Ubuntu is installed (step 2):

```bash
lspci -D -d 10de::0300
```

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do echo "== $d"; sudo lspci -vv -s "$d" | grep -E 'Region 1:|BAR 1:|LnkSta:'; done
```

Each card must show a BAR 1 at least as large as its memory: `Region 1: ... [size=32G]` and
`BAR 1: current size: 32GB` on an RTX 3090, `16G` / `16GB` on an RTX 3080.

If it shows `256M`, Resizable BAR is not active: turn it on in the BIOS if the BIOS has the option. If it has none, or
the card's vBIOS lists nothing above 256 MB (`supported: 64MB 128MB 256MB`),
[step 4b](#4b-a-bar1-at-least-as-large-as-each-cards-memory) gives the card its full window with geforce-bar1-resize,
with no vBIOS update and no BIOS option. Nothing after step 4b works with a 256 MB BAR1.

`LnkSta` showing `2.5GT/s (downgraded)` at idle is normal: the link slows down to save power and speeds up under load.

The width (`Width x4`) does not drop at idle. Compare it with what the slot is wired for, from the board's manual (the
test rig's B550 chipset slot: x4). `LnkCap` is what the card itself can do (x16 on an RTX 3090), not the slot. A width
below the slot's wiring, such as `Width x2 (downgraded)` in a x4 slot, means the card is not fully seated, or the slot
shares its lanes with an M.2 drive or another slot (the manual says which). P2P with that card runs at that width, so
the step is for the owner at the machine: reseat the card, or free the shared lanes, and check again. On the test rig
an RTX 3090 in the x4 chipset slot came up at x2 after the cards had been moved, and at x4 after a reseat
([troubleshooting](troubleshooting.md#one-pair-runs-at-half-the-speed-of-the-others)).

```bash
mokutil --sb-state
```

The output must be `SecureBoot disabled`.

## 2. Ubuntu base

This step gives you an up-to-date Ubuntu 26.04 to work on. Install Ubuntu 26.04. It is fine to tick "install
third-party drivers" in the installer, because step 3 replaces that driver anyway. Then:

```bash
sudo apt update && sudo apt full-upgrade -y
```

```bash
sudo reboot
```

On a machine that is installed already, and kept as it is by its owner, this step may be skipped: nothing later needs
the other updates. Step 7 then installs only what is missing, for the kernel that runs now. A kernel update later
turns P2P off until [step 17](#17-kernel-and-driver-updates) is done.

> A fresh 26.04 install and one upgraded from 24.04 differ in one way that matters here: a fresh install builds the
> initramfs with **dracut**, which copies the NVIDIA driver into it. Step 16a handles that. (The installer may have put
> in a precompiled driver package of another version, 595 on my install; step 3 replaces it either way.)

<a id="3-nvidia-driver-6157109-open-kernel-modules-from-the-ubuntu-archive"></a>
## 3. NVIDIA driver 620.73.04 (open kernel modules) from the Ubuntu archive

This step installs the one driver version the patched build fits: 620.73.04, from Ubuntu's own packages. First see
whether another driver's packages are held, because apt does not replace held packages:

```bash
apt-mark showhold
```

- **Nothing, or only packages with `620` in their name:** install 620 by name (`ubuntu-drivers devices` lists the same
  package as recommended). An unheld driver of another branch, such as the 595 Ubuntu's installer may put in, is
  replaced by this command:

  ```bash
  sudo apt install -y nvidia-driver-620-open
  ```

- **Packages of another branch** (`nvidia-driver-580`, `libnvidia-compute-595`, ...): do not run the command above. It
  stops with `Unable to satisfy dependencies`. Follow [Coming from another driver
  branch](#coming-from-another-driver-branch-580-595-) below, then come back to the reboot and the checks.
- **This guide's earlier version (615.71.09 and its boot install):** do not run this step; step 17 has
  [the way up](#from-61571-09-to-62073-04). Ubuntu's archive no longer has 615.71.09: `nvidia-driver-615-open` now
  installs 620.73.04 through a transitional package.

```bash
sudo reboot
```

Check:

```bash
cat /proc/driver/nvidia/version
```

The first line must contain `NVIDIA UNIX Open Kernel Module for x86_64  620.73.04`.

```bash
dpkg -l | grep -E 'nvidia-(driver|dkms|firmware)-620'
```

Expected: `nvidia-dkms-620-open`, `nvidia-driver-620-open` and `nvidia-firmware-620-620.73.04`, all at version
`620.73.04-...`.

```bash
ls -l /lib/firmware/nvidia/620.73.04/
```

`gsp_ga10x.bin` and `ucodes_ga10x.bin` must be there. They come from the `nvidia-firmware-620-620.73.04` package. The
patched modules need exactly this firmware.

### Coming from another driver branch (580, 595, ...)

This replaces a driver whose packages are held, such as NVIDIA's closed 580. The plain install stops with a line like
this, because the 620 packages conflict with the held ones:

```
nvidia-kernel-common-620:amd64 Conflicts nvidia-kernel-common [selected nvidia-kernel-common-580:amd64=580.178.04-...]
```

The commands below are written for 580. For another branch, put its number in place of each `580`. Keep a list of the
holds, to see later what was there:

```bash
apt-mark showhold | tee ~/holds-before-620.txt
```

Release them. `dpkg -l` marks a held package `hi`, not `ii`, so the pattern takes both:

```bash
dpkg -l | awk '/^(ii|hi)/ && $2 ~ /-580/ {print $2}' | xargs sudo apt-mark unhold
```

Check: `apt-mark showhold` lists nothing with `580` in its name.

Look at what apt would do, without changing anything. One command installs 620 and removes every 580 package (apt
does not remove them on its own):

```bash
apt-get -s install nvidia-driver-620-open $(dpkg -l | awk '/^(ii|hi)/ && $2 ~ /-580/ {print $2 "-"}')
```

Expected: a summary such as `0 upgraded, 21 newly installed, 21 to remove`, every `Remv` line a package with `580` in
its name, and every `Inst` line one with `620`. If anything else is on the list, stop and find out why first. Then
the same command for real:

```bash
sudo apt install -y nvidia-driver-620-open $(dpkg -l | awk '/^(ii|hi)/ && $2 ~ /-580/ {print $2 "-"}')
```

DKMS builds the stock 620 modules for every installed kernel. A line
`dpkg: nvidia-kernel-common-580: dependency problems, but removing anyway as you requested` is expected: its 620
replacement comes in the same run. Until the reboot the old driver stays loaded, so `nvidia-smi` may print
`Driver/library version mismatch`; the reboot ends that. Now the reboot and the checks at the top of this step, then
the [hold](#pin-the-driver-version). On my test rig this took NVIDIA's closed 580.178.04 out (21 packages out, 21 in)
and the stock 620.73.04 came up after the reboot.

### Leftovers of Ubuntu's prebuilt modules

This clears out what an earlier driver install can leave behind. If the machine had Ubuntu's prebuilt NVIDIA modules
before (`linux-modules-nvidia-595-<kernel>`, for example from `ubuntu-drivers`), check that none of their packages are
left:

```bash
dpkg -l | awk '/^(ii|hi)/ && $2 ~ /^linux-(modules|objects|signatures)-nvidia/ && $2 !~ /-620/ {print $2}'
```

Expected: nothing. If it lists packages, remove what the check lists (a held one needs `sudo apt-mark unhold` first):

```bash
sudo apt purge $(dpkg -l | awk '/^(ii|hi)/ && $2 ~ /^linux-(modules|objects|signatures)-nvidia/ && $2 !~ /-620/ {print $2}')
```

apt lists what it will remove before it asks: only those packages, nothing with `620` in its name.

Why: a switch from another driver branch can leave `linux-objects-nvidia-595-<kernel>` and
`linux-signatures-nvidia-<kernel>` installed. Their files in `/lib/modules/<kernel>/kernel/nvidia-595/bits/` made
`p2p-load.sh` stop in step 13 before fork commit `4c5a97a` (an outside report;
[troubleshooting](troubleshooting.md#p2p-loadsh-nvidiakosig-not-found-then-neither-the-stock-driver-nor-the-build)).
Nothing of the 620 driver depends on them.

### Pin the driver version

This keeps an update from breaking the driver later. The patched kernel modules only work with userspace 620.73.04:
the driver's other parts, such as `libcuda` and `nvidia-smi`. If apt (or unattended-upgrades) moves the 620 packages
to a newer upstream release, `nvidia-smi` fails with `Driver/library version mismatch`. Hold every 620 package:

```bash
dpkg -l | awk '/^(ii|hi)/ && $2 ~ /620/ {print $2}' | xargs sudo apt-mark hold
```

```bash
apt-mark showhold
```

Expected: about 20 packages (21 on my three-card machine), every one with `620` in its name. (Undo later with
`apt-mark unhold`, the same way.) Hold them now even if you only try the driver by hand for a while: the boot install
(step 16) is when it matters, and a three-card rig that ran the patched driver by hand for days had none held.
`p2p-install.sh` warns when installed 620 packages are not held (since fork commit `2d07df9`).

## 4. IOMMU in passthrough mode

This step makes sure the copies between your cards arrive. The IOMMU is the part of the CPU that checks which device
may touch which memory. The patch needs the IOMMU either off or in passthrough mode, where it lets the traffic between
the cards pass. Add `iommu=pt` to `GRUB_CMDLINE_LINUX_DEFAULT`. On an **Intel** CPU add `intel_iommu=on iommu=pt`
instead. Do not skip it because P2P seems to work without it: on two machines the copies were dropped or came back
wrong (below).

AMD:

```bash
sudo sed -i 's/^GRUB_CMDLINE_LINUX_DEFAULT="\(.*\)"/GRUB_CMDLINE_LINUX_DEFAULT="\1 iommu=pt"/' /etc/default/grub
```

Intel:

```bash
sudo sed -i 's/^GRUB_CMDLINE_LINUX_DEFAULT="\(.*\)"/GRUB_CMDLINE_LINUX_DEFAULT="\1 intel_iommu=on iommu=pt"/' /etc/default/grub
```

```bash
grep ^GRUB_CMDLINE_LINUX_DEFAULT /etc/default/grub
```

Expected: `GRUB_CMDLINE_LINUX_DEFAULT="quiet splash iommu=pt"` (Intel: `"quiet splash intel_iommu=on iommu=pt"`)

```bash
sudo update-grub && sudo reboot
```

Check:

```bash
cat /proc/cmdline
```

It must contain `iommu=pt`. A `crashkernel=...` option there is Ubuntu's default and fine.

```bash
sudo dmesg | grep -i 'Default domain type'
```

Expected: `iommu: Default domain type: Passthrough (set via kernel command line)`

**Why not to skip it.** On a machine with two Tesla V100s and NVIDIA's stock driver, CUDA reported peer access while
the IOMMU silently dropped the copies in one direction. An outside report saw every copy between two Tesla P40s on an
Intel X99 board come back wrong
([troubleshooting](troubleshooting.md#peer-copies-faster-than-the-link-allows-or-io_page_fault-from-nvidia)).

**About `amd_iommu=on`.** On AMD the IOMMU is on whenever the BIOS enables it. `amd_iommu=on` is not a valid
option: the kernel logs `AMD-Vi: Unknown option - 'on'` and ignores it. Both test runs had it, harmlessly.

## 4b. A BAR1 at least as large as each card's memory

This step gives each card a memory window large enough for P2P: P2P needs each card's BAR1 (its memory window,
`Region 1`) to be at least as large as its memory. Check it as in step 1:

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do echo "$d $(sudo lspci -vv -s $d | grep -oE 'Region 1:.*|BAR 1: current size.*' | tr '\n' ' ')"; done
```

- **Every card shows at least its memory** (`[size=32G]` on an RTX 3090, `16G` on a 10 or 12 GB RTX 3080): go on to
  step 5.
- **A card shows less** (`[size=256M]`), and the BIOS has a Resizable BAR option that is off: turn it on, reboot, check
  again.
- **Otherwise**: the BIOS has no such option, or the card itself offers nothing larger (`supported: 64MB 128MB 256MB`).
  That is every Turing card (RTX 20, GTX 16) and many RTX 30 cards, RTX 3090s included. Install geforce-bar1-resize,
  as the rest of this step describes. A vBIOS update is not needed.

**What geforce-bar1-resize does.**
[geforce-bar1-resize](https://github.com/Cinderella-Man/geforce-bar1-resize) enlarges BAR1 at every boot, before the
NVIDIA driver loads. Nothing is flashed, a boot without it returns the stock window, and it needs no Resizable BAR
option in the BIOS. It does need **Above 4G Decoding** on ([step 1](#1-bios); MSI: *Above 4G memory/Crypto Currency
mining*): without it the resize fails with `No space left on device`. It works through the card's frame-buffer size
override in PCI config space (`0x610`), the `0x610` in its output below.

**Where it worked.** It gave 32 GiB to RTX 3090s whose vBIOS stops at 256 MB
([three-cards.md](three-cards.md#bar1-on-cards-without-resizable-bar)), also on an X99 board without any Resizable BAR
option, where two RTX 3090s of the same model took different routes (an outside report,
[the report](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md)), and 8 GB and 4 GB to the
Turing cards of the test rig ([turing.md](turing.md)).

I reviewed its code (no network access, no writes outside its documented files; its optional "layout" kernel module
stays unused here). Pin the reviewed commit. If `git` is missing, install it first with the `apt` line of step 6:

```bash
cd ~
git clone https://github.com/Cinderella-Man/geforce-bar1-resize.git
cd geforce-bar1-resize
git checkout 0fe3e4b2a62fde1dcf1e0c32ebdead6db1d43737
```

geforce-bar1-resize is a fork of [noon-at-cgn's](https://github.com/noon-at-cgn/geforce-bar1-resize), by the author
of the patched driver. The fork is upstream's `5346660` plus my own fixes.

Now ask the tool what it would do. This check is read-only. Run it for one card at a time, with its memory size (`24G`
for an RTX 3090, `10G` or `12G` for an RTX 3080, `8G`, `6G`, `4G` for the Turing cards):

```bash
sudo scripts/geforce-bar1-resize check --vram 24G 0000:01:00.0
```

The card must show six lines starting with `ok` (S1 to S6) and a `PLAN` line: `arm 0x610 VAL=9, resize to 32768 MiB`
for a 24 GB card (`VAL=8` and 16384 MiB for 10 and 12 GB, `VAL=7` and 8192 MiB for 6 and 8 GB, `VAL=6` and 4096 MiB for
4 GB), or `resize-only to ...` for a card that already lists the size.

A card behind a chipset or other PCIe switch also prints `behind a PCIe switch: yes`. On RTX 30 cards the kernel grew
the windows by itself ([three-cards.md](three-cards.md#bar1-on-cards-without-resizable-bar)). Turing cards need
[T2](#t2-add-the-usb-c-pre-step) first, in the box below.

Install it with the layout module off, dry run first:

```bash
sudo ./install.sh --dry-run --layout off --enable
```

```bash
sudo ./install.sh --layout off --enable --yes
```

The installer records each card's memory while the driver runs (step 3), so the next boot enlarges it. If the cards
already have the large window in this boot (resized by hand earlier, for a trial), `check` prints
`PLAN none: BAR1 already 32768 MiB, skip`: that describes this boot only, and the installed service still enlarges
them at the next one (on a three-card X570 rig, 2026-11-30: `armed and resized to 32768 MiB` and
`resized to 32768 MiB` in its journal after the reboot).

Then let the tool write the driver setting for [dynamic BAR1](glossary.md#static-and-dynamic-bar1) for every card, not
only for those it enlarges through `0x610`. The patched driver needs dynamic BAR1 on every card (step 11b):

```bash
sudo sed -i 's/^DRIVER_OPTION=auto$/DRIVER_OPTION=on/' /etc/geforce-bar1-resize.conf
sudo geforce-bar1-resize driver-option --write
```

**On a fresh 26.04 install, do [step 16a](#16a-keep-the-nvidia-driver-out-of-the-initramfs) now, before the reboot.**
The resize has to run before the NVIDIA driver loads. On a fresh 26.04 install dracut copies the driver into the
initramfs (the 620 install does it again), so it loads first, and the resize logs `already bound to nvidia, skip`.

<details>
<summary><b>Turing cards (RTX 20, GTX 16): add the USB-C pre-step now</b></summary>

#### T2. Add the USB-C pre-step

This makes room for the larger window on RTX 20 and GTX 16 cards, where the resize otherwise fails with
`No space left on device`. [`tools/turing/gpu-usbc-off`](../tools/turing/gpu-usbc-off) removes the cards' USB-C
functions before the resize. Run it before the resize tool, through a systemd drop-in (the tool's own files stay
unchanged). The script is in this guide's checkout: if you have not cloned the guide yet, do the `git clone` of step 6
first.

```bash
cd ~/how-to-enable-p2p-on-nvidia-gpus
sudo install -m 0755 tools/turing/gpu-usbc-off /usr/local/sbin/gpu-usbc-off
sudo mkdir -p /etc/systemd/system/geforce-bar1-resize.service.d
printf '[Service]\nExecStartPre=/usr/local/sbin/gpu-usbc-off\n' | sudo tee /etc/systemd/system/geforce-bar1-resize.service.d/10-gpu-usbc-off.conf
sudo systemctl daemon-reload
```

Side effect: the cards' USB-C ports do not work while this is in place.

Why it is needed: RTX 20 and GTX 16 cards have a USB-C controller (and a UCSI function) next to the GPU. Their address
ranges sit in the same window as the GPU's BAR1, and the kernel refuses to grow a window that holds another device's
range: the resize fails with `No space left on device`. Remove those two functions first and the kernel's own resize
grows every window up to the [root port](glossary.md#root-port-host-bridge-socket) by itself, also behind the B550
chipset, and without touching the chipset's other devices (network, SATA, USB). `gpu-usbc-off` does exactly that: it
removes only NVIDIA functions of class USB xHCI (`0c0330`) or UCSI (`0c8000`) that share a slot with an NVIDIA GPU.

Larger windows on Turing are not new in themselves. [NvStrapsReBar](https://github.com/terminatorul/NvStrapsReBar)
does it by flashing a modified UEFI onto the motherboard, cmp50hx-unlock with kernel and firmware patches, and
geforce-bar1-resize alone already reached 4 GB on a user's GTX 1650. What T2 adds is a way to make room where the
resize fails for lack of it: no flashing, no kernel patches and no boot options, even behind a chipset.

This step also has a page of its own, for owners of these cards who want only the large window, not P2P:
[how-to-enable-resizable-bar-on-rtx-20-and-gtx-16-gpus](https://github.com/Cinderella-Man/how-to-enable-resizable-bar-on-rtx-20-and-gtx-16-gpus).

</details>

Reboot and check:

```bash
sudo reboot
```

```bash
journalctl -b -u geforce-bar1-resize --no-pager -o cat | grep -E 'armed and resized|resized to|skip|failed'
```

Expected, per card: `... armed and resized to 32768 MiB` (or `resized to ...` for a resize-only card). A card whose
window the BIOS made large enough already prints `BAR1 already 32768 MiB, skip`, which is fine. A card the tool has
not seen with the driver yet prints `route skip: VRAM unknown (driver never seen this card); recorded when the driver
loads, enlarged next boot`: fine too if its `Region 1` already shows its memory; otherwise reboot once more, and the
next boot enlarges it. Then the check command at the top of this step: every `Region 1` at least the card's memory.
And the driver must have started on every card with the new window. The [kernel log](glossary.md#kernel-log), read
with `sudo dmesg`, shows it:

```bash
sudo dmesg | grep -E 'RmInitAdapter failed|kbusVerifyBar2' || echo clean
```

It must print `clean`. If it prints `kbusVerifyBar2_GM107: ... returned garbage` and `RmInitAdapter failed`, the
windows moved to addresses the CPU does not pass on to the cards, as on an Intel X79 board in an outside report:
[troubleshooting](troubleshooting.md#after-the-bar1-resize-every-card-fails-kbusverifybar2_gm107--returned-garbage).
A machine with many cards may need a larger 64-bit window per root bridge in the BIOS (eight RTX 3090 on a WRX80 board
needed `ResourceSizeForEachRb`).

## 5. CUDA Toolkit 13.5

This step installs NVIDIA's compiler `nvcc`, which builds the integrity test and the test programs. These are NVIDIA's
local-repo installer commands for Ubuntu 26.04, as run on the test rig:

```bash
cd ~
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2604/x86_64/cuda-ubuntu2604.pin
sudo mv cuda-ubuntu2604.pin /etc/apt/preferences.d/cuda-repository-pin-600
wget https://developer.download.nvidia.com/compute/cuda/13.5.0/local_installers/cuda-repo-ubuntu2604-13-5-local_13.5.0-1_amd64.deb
sudo dpkg -i cuda-repo-ubuntu2604-13-5-local_13.5.0-1_amd64.deb
sudo cp /var/cuda-repo-ubuntu2604-13-5-local/cuda-*-keyring.gpg /usr/share/keyrings/
sudo apt-get update
sudo apt-get -y install cuda-toolkit-13-5
```

The download is about 3.9 GB. `dpkg -i` prints that the repository's GPG key "does not appear to be installed": the
next line, the `cp` of the keyring, fixes that. You can delete the `.deb` once the install is done.

> Install **`cuda-toolkit-13-5`** only. Do not install the `cuda` or `cuda-drivers` metapackages: they pull in NVIDIA's
> own driver packages, which replace Ubuntu's 620.73.04.

Put `nvcc` on the PATH:

```bash
echo 'export PATH=/usr/local/cuda/bin:$PATH' >> ~/.bashrc && source ~/.bashrc
```

```bash
nvcc --version | tail -2
```

Expected: `Cuda compilation tools, release 13.5, V13.5.37`, then a `Build cuda_13.5...` line. If it says
`release 12.4`, the `nvcc` found first is Ubuntu's own `nvidia-cuda-toolkit` in `/usr/bin`
([troubleshooting](troubleshooting.md#a-build-or-vllms-first-start-picks-ubuntus-older-cuda-124)).

The line in `~/.bashrc` reaches only a terminal you type in. Two kinds of commands do not see it:

- **Commands sent one at a time over SSH**, as an AI agent on another computer does: Ubuntu's `~/.bashrc` stops at its
  top for them. Put `export PATH=/usr/local/cuda/bin:$PATH;` at the start of each such command.
- **Commands run with `sudo`**: `sudo` sets a `PATH` of its own. The integrity test of step 14 runs under `sudo`; its
  build looks in `/usr/local/cuda` by itself.

> **Toolkit and driver match.** Driver 620.73.04 supports CUDA **13.5** (`nvidia-smi` shows `CUDA UMD Version: 13.5`),
> the toolkit's version. The commands below still compile with **`-arch=native`** (native code for the installed
> cards, no PTX for the driver to compile at start). With an older driver than the toolkit, a plain `nvcc` build fails
> at run time with `the provided PTX was compiled with an unsupported toolchain`; `-arch=native` avoids that too.

## 6. Baseline: P2P is off with the stock driver

This step shows where you start: with the stock driver, the cards cannot reach each other. Clone this guide's newest
release onto the machine first. The small test programs are in `tools/`. The NVIDIA benchmarks are git submodules, fetched only
when you ask for them (see [benchmarks.md](benchmarks.md)):

```bash
sudo apt install -y git
```

```bash
cd ~
git clone --branch v2026.12.20.2 https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus.git
cd how-to-enable-p2p-on-nvidia-gpus
```

Git's note about a "detached HEAD" is expected: the clone holds the release.

```bash
nvcc -O2 -arch=native tools/p2p_access.cu -o tools/p2p_access
nvcc -O2 -arch=native tools/p2p_bandwidth.cu -o tools/p2p_bandwidth
nvcc -O2 -arch=native tools/pcie_bandwidth.cu -o tools/pcie_bandwidth -lnvidia-ml
```

```bash
nvidia-smi topo -p2p r
```

```bash
./tools/p2p_access
```

Expected with the stock driver: `topo -p2p r` shows [`GNS`](glossary.md#ok-gns-cns-tns-ns) (GPU not supported) or
`NS` (not supported) between the cards, and `p2p_access` prints `NO`. Either code means no P2P: `NS` came with an RTX
3060 and an RTX 3090 on the stock 620.73.04. The legend under the table lists every code the tool knows, `DR`
(disabled by a driver setting) among them; only the code between your cards matters. `./tools/p2p_bandwidth` prints
`CanAccessPeer 0->1: 0, 1->0: 0` and exits with status 1.

## 7. Build prerequisites

This step installs what the driver build needs:

```bash
sudo apt install -y git build-essential dkms linux-headers-$(uname -r) pciutils pahole
```

On a machine whose owner keeps its packages as they are, add `--no-upgrade` after `install`: a package that is
installed already then stays at its version, where plain `apt install` would update it.

Check:

```bash
dpkg -s git build-essential dkms linux-headers-$(uname -r) pciutils pahole | grep -c '^Status: install ok installed'
```

Expected: `6`.

`pahole` matters. Ubuntu's kernel has `CONFIG_DEBUG_INFO_BTF_MODULES=y`, and without `pahole` the module build fails at
its last step. It was the second build failure on the test rig. (Plain upstream also failed in the CXL code. The fork
fixes that, see step 9.)

## 8. Get the patched driver source

This step fetches the source of the patched driver, at the commit this guide was written against. Clone the fork and
pin that commit:

```bash
cd ~
git clone https://github.com/Cinderella-Man/geforce-dynbar1-p2p.git
cd geforce-dynbar1-p2p
git checkout 35e997e03a2370d24232965a650f8992aa663e60
```

```bash
git log --oneline -3
```

Expected:

```
35e997e0 contrib: integrity build finds /usr/local/cuda under sudo; p2p-enable.sh counts no PASS older than the build
6a58f0e5 README: two RTX 3060 reports (GA104 on a B550; GA106 + GA104 with the chip shim on an X570)
a4afe2ef contrib: p2p-check.sh --integrity says NO P2P when the driver refuses every pair
```

Is the code safe to load? See [security-review.md](security-review.md): everything in the fork that is not NVIDIA's
official 620.73.04 source was reviewed, and no malicious code was found.

What you just fetched: the patched driver is
[Cinderella-Man/geforce-dynbar1-p2p](https://github.com/Cinderella-Man/geforce-dynbar1-p2p).
That is a fork of [noon-at-cgn/geforce-dynbar1-p2p](https://github.com/noon-at-cgn/geforce-dynbar1-p2p): NVIDIA's open
kernel modules 620.73.04 with a dynamic-BAR1 P2P patch series, plus the fixes it needs to build and run on Ubuntu
26.04 (step 9). Only the **kernel modules** are replaced. The user space (`libcuda`, `nvidia-smi`) stays Ubuntu's stock
620.73.04 packages. (This guide's earlier version pinned the fork's 615.71.09 build, commit `13533a2`; that one needs
Ubuntu's 615.71.09 packages, which the archive no longer has.)

## 9. What the fork changes compared to upstream (nothing to do)

There is nothing to run in this step. What the fork changes, commit by commit: [how-it-works.md](how-it-works.md).

## 10. Build

This step builds the patched driver from that source: five kernel modules.

```bash
make modules -j"$(nproc)"
```

On the test rig (12 cores) this takes one to two minutes. The build failed only if `make` exits non-zero or one of the
five `kernel-open/*.ko` is missing. Warnings do not count, and their text changes with the kernel build. Seen so far:
thousands of `objtool` lines on `nvidia.o` and `nvidia-modeset.o` (`'naked' return found in MITIGATION_RETHUNK
build`, `call without frame pointer save/setup`), `Skipping BTF generation for <module>.ko due to unavailability of
vmlinux` on some kernels, and compiler warnings such as `-Wformat` in `uvm_migrate_pageable.c` or
`-Wframe-larger-than` in `nvidia-drm-drv.c`.

Record the checksums of the build:

```bash
(cd kernel-open && sha256sum nvidia*.ko > SHA256SUMS)
```

`SHA256SUMS` pins the build. The scripts refuse any `.ko` that does not match it, so re-run that line after every
rebuild.

Check:

```bash
cd kernel-open && for f in nvidia*.ko; do echo "== $f"; modinfo "$f" | grep -E '^(version|vermagic):'; done; cd ..
```

Every module must report `version: 620.73.04` and a `vermagic` that starts with `$(uname -r)`. You get five modules:
`nvidia`, `nvidia-modeset`, `nvidia-drm`, `nvidia-uvm`, `nvidia-peermem`.

## 11. Configure

This step tells the scripts which cards and which build to use, and tells the driver to use dynamic BAR1 on each card.

### 11a. Scripts: which cards, which build

`contrib/config.sh` needs the card addresses (`GPUS`) and the full path of `kernel-open` (`OUT`). Append them:

```bash
cat >> contrib/config.sh <<EOF

# --- local settings ---
GPUS="$(lspci -D -d 10de::0300 | awk '{print $1}' | xargs)"
OUT="$PWD/kernel-open"
EOF
```

```bash
tail -3 contrib/config.sh
```

Expected (your addresses and home directory):

```
# --- local settings ---
GPUS="0000:04:00.0 0000:2b:00.0"
OUT="/home/<you>/geforce-dynbar1-p2p/kernel-open"
```

Spaces between the addresses, inside one pair of quotes, never commas.

### 11b. Driver: dynamic BAR1 for each card (`RMForceStaticBar1=0`)

The patch needs `RMForceStaticBar1=0` for each card. Without it the driver keeps static BAR1 and refuses the pair. If
you installed geforce-bar1-resize in [step 4b](#4b-a-bar1-at-least-as-large-as-each-cards-memory), it wrote this line
for every card (`DRIVER_OPTION=on`): only run the `modprobe -c` check below. If every card got its window from the
BIOS, write the per-card line by hand. Use the file name geforce-bar1-resize would use, because the scripts look for it:

```bash
LINE=$(for g in $(lspci -D -d 10de::0300 | awk '{print $1}'); do printf 'pci=%s;RMForceStaticBar1=0;' "$g"; done)
echo "options nvidia NVreg_RegistryDwordsPerDevice=\"$LINE\"" | sudo tee /etc/modprobe.d/zz-geforce-bar1-resize.conf
```

```bash
sudo modprobe -c | grep NVreg_RegistryDwordsPerDevice
```

Expected: `options nvidia NVreg_RegistryDwordsPerDevice="pci=0000:04:00.0;RMForceStaticBar1=0;pci=0000:2b:00.0;RMForceStaticBar1=0;"`

The separators here are semicolons. In `GPUS` they are spaces.

### 11c. Read-only check

This shows what the scripts make of your cards. It changes nothing:

```bash
contrib/p2p-check.sh --pairs
```

What matters at this point is that each card is listed with its chip and a BAR1 at least its VRAM: two RTX 3090s are
both `GA102` with `BAR1 32768 MiB, VRAM 24576 MiB`.

The command judges the options of the **running** driver. Right after 11b that is still the stock driver loaded at
boot, which has not seen the new setting yet, so on a first run it prints:

```
0000:04:00.0 <-> 0000:2b:00.0: untested (GA102 + GA102): run p2p-check.sh --integrity on a trial load ..., then enable with: p2p-enable.sh --yes ...; static BAR1 on 0000:04:00.0 0000:2b:00.0 (no RMForceStaticBar1=0 ...)
```

That is expected here. Do **not** run `p2p-enable.sh` for GA102 cards; they never need it. Once a driver has loaded
with the 11b setting (after the trial load in step 13, or after any reboot), the same command prints
`verified (on, GA102 + GA102: both cards have passing integrity-test reports)` for RTX 3080, 3080 Ti, 3090 and
3090 Ti cards. A GA102 card that is not on the fork's list prints `on by default, untested (...)`: nobody has sent
an integrity-test report for that card yet.

**A card on another chip** (an RTX 3060 beside an RTX 3090, a Turing card) is listed with its own chip and
`(opt-in)`, with `RMDynBar1P2PEnable running '' next load ''`, and the pair line names it:

```
0000:04:00.0 <-> 0000:2b:00.0: untested (GA102 + GA106): run p2p-check.sh --integrity on a trial load (README, Opt-in), then enable with: p2p-enable.sh --yes 0000:2b:00.0
```

Expected too, and nothing to do yet: the order it names is this page's. Step 13 loads with `P2P_ENABLE=1` (the opt-in
for the trial), step 14 runs the integrity test (with the shim of box T5 for two different chips), and
[step 16](#cards-that-need-the-opt-in) runs `p2p-enable.sh` for that card, so that every boot has the opt-in.

## 12. Prepare the live swap: stop everything that reloads the stock driver

This step keeps the patched driver in place once step 13 has loaded it. Without it, Ubuntu's own rules put the stock
driver back right after the swap. **This is the step that cost hours on the test rig**: do all three parts. The
reason is at [the end of the step](#why-step-12-is-needed).

### 12a. Disable the `remove` rules (override in /etc, the package file stays untouched)

This stops udev from unloading the patched modules:

```bash
sudo cp /usr/lib/udev/rules.d/71-nvidia.rules /etc/udev/rules.d/71-nvidia.rules
sudo sed -i '/^ACTION=="remove".*modprobe -r/ s/^/# /' /etc/udev/rules.d/71-nvidia.rules
sudo udevadm control --reload-rules
```

```bash
grep -n 'modprobe' /etc/udev/rules.d/71-nvidia.rules
```

All three `ACTION=="remove" ... modprobe -r` lines must now start with `# `. The `add` lines stay active. With the
patched modules already loaded they are no-ops.

### 12b. Stop and mask nvidia-persistenced

This stops a service that holds the cards. `nvidia-persistenced` holds `/dev/nvidia*`, and the same rules file starts
it on every driver `add` event (`SYSTEMD_WANTS`). A plain `stop` is not enough, because the next event starts it
again. Mask it:

```bash
sudo systemctl stop nvidia-persistenced
sudo systemctl mask nvidia-persistenced
```

If you have your own units with `Wants=nvidia-persistenced.service` or anything else that runs `nvidia-smi` at events
(a power-limit service, monitoring, containers), stop them too.

### 12c. Stop the desktop and check that nothing holds the GPUs

The cards must be idle while the driver is swapped. Stop the desktop:

```bash
sudo systemctl stop display-manager
```

```bash
sudo fuser -v /dev/nvidia* /dev/dri/* 2>&1
```

In the good case this prints **nothing** (and exits with status 1). If it lists processes, stop them, or set
`DRAIN_CMD` and `RESTORE_CMD` in `contrib/config.sh`.

### Why step 12 is needed

`p2p-load.sh` unloads the stock modules and insmods the patched ones while udev is paused. When udev resumes, it
replays the events it held back. Ubuntu's `/usr/lib/udev/rules.d/71-nvidia.rules` runs
`modprobe -r nvidia-modeset / nvidia-drm / nvidia-uvm` on the `remove` event of the nvidia driver. That unloads the
patched stack, and the next `add` event loads the **stock** modules again. After that the two rules keep
ping-ponging: about 1000 unload/reload cycles in an hour on the test rig, one every ~4 s. See
[troubleshooting.md](troubleshooting.md#the-driver-keeps-reloading-every-few-seconds).

## 13. Trial load (nothing is installed; a reboot returns to stock)

This step puts the patched driver in place of the running one, as a trial. Nothing is installed, and a reboot returns
to the stock driver. Look at the plan first:

```bash
cd ~/geforce-dynbar1-p2p
sudo env P2P_ENABLE=1 contrib/p2p-load.sh --dry-run
```

Read the plan, then:

```bash
sudo env P2P_ENABLE=1 contrib/p2p-load.sh --yes
```

`P2P_ENABLE=1` writes `RMDynBar1P2PEnable=1` for each card. On GA102 the route is on by default, so this is the same
thing, made explicit. A card that needs the opt-in gets it this way for the trial only. It is what was run on the test
rig.

**Verify that the patched modules are the ones loaded and stay loaded.** The `check` lines at the end of
`p2p-load.sh`'s output are the first look. A minute later, run this:

```bash
for m in nvidia nvidia_modeset nvidia_drm nvidia_uvm; do printf '%-16s loaded=%-26s build=%s\n' "$m" "$(cat /sys/module/$m/srcversion 2>/dev/null || echo NOT_LOADED)" "$(modinfo -F srcversion kernel-open/${m//_/-}.ko)"; done
```

`loaded` must equal `build` on every line. `nvidia` and `nvidia_uvm` are the two that differ from stock.
`nvidia_modeset` and `nvidia_drm` have the same srcversion in both builds, so they prove nothing.

```bash
sudo dmesg | grep 'loading NVIDIA UNIX' | tail -3
```

The last line must show your own build (`Release Build (<you>@<host>) <build date>`), not NVIDIA's
`dvs-builder@...`. If new lines keep appearing every few seconds, the reload loop is running. Go back to step 12.

The real test is the number of driver loads since boot. With step 12 in place it is exactly **2** (stock at boot, then
yours) and stays 2. That is what both test runs saw. If it keeps growing, the reload loop is running:

```bash
sudo dmesg | grep -c 'loading NVIDIA UNIX'
```

(Do not count `modprobe -r` lines in the journal instead: udev logs a `modprobe -r` only when it fails, and `sudo` or
Tailscale SSH also log your own commands that contain the text.)

```bash
nvidia-smi topo -p2p r
```

Expected: `OK` between the two GPUs (instead of `GNS`). `OK` says only that the driver
[offers](glossary.md#offered-and-verified) P2P for the pair, not that the data arrives: step 14 checks that
([cases where `OK` was wrong](compatibility.md#ok-is-not-proof)).

**Power and clock settings: set them again.** The swap unloads the driver, and every setting made with `nvidia-smi`
since boot goes with it: power limits (`-pl`), locked clocks (`-lgc`), persistence mode. With `nvidia-persistenced`
masked (12b), a setting made now also lasts only while a program holds the card. If your cards need such settings to
run stable (in an outside report, four RTX 2080 Ti [fell off the bus](glossary.md#falls-off-the-bus),
[`Xid 79`](glossary.md#xid), without a 1650 MHz clock lock), set them again right after the load, persistence mode
first:

```bash
sudo nvidia-smi -pm 1
```

```bash
sudo nvidia-smi -pl 150 && sudo nvidia-smi -lgc 1650
```

(Your own values.) Or put the same commands in `RESTORE_CMD` in `contrib/config.sh`: `p2p-load.sh` and
`p2p-rollback.sh` run it at their end.

**If a card fails to start** (`RmInitAdapter failed` in `sudo dmesg`), reboot. Do not unload the driver by hand
(`modprobe -r`, `rmmod`): in an outside report that crashed the kernel
([troubleshooting](troubleshooting.md#after-the-bar1-resize-every-card-fails-kbusverifybar2_gm107--returned-garbage)).

## 14. Integrity test

This step proves that the data arrives: the [integrity test](glossary.md#integrity-test) copies between the cards in
both directions and compares every word. Only this verifies your pair. A pair of two different chips (an RTX 3060 with
an RTX 3090, two different Turing chips) runs it with the shim instead: open box T5 below.

**Stop every program using the cards first**, including containers that still have a model loaded.
The test allocates up to 4 GiB per card by default. On [four RTX 3080s](../reports/epyc-7452_huananzhi-h12d-8d_4x-rtx3080-20gb.md),
the machine reset during the test with a model loaded. All six pairs passed after the owner stopped the container.

```bash
sudo contrib/p2p-check.sh --integrity
```

The test's first build takes the newest CUDA toolkit the driver runs, from `/usr/local/cuda` too, and names it
(`Build cuda_13.5...`). Its `nvlink warning : Skipping incompatible '.../libdl.a'` lines are harmless.

The last line must be `ALL PASS`. If it is not, look the output up in [troubleshooting.md](troubleshooting.md) before
you go on. Then the kernel log must have no new errors; this prints nothing on a clean run (boot lines such as
`AER: enabled with IRQ ...` do not match):

```bash
sudo dmesg | grep -E 'Xid|PCIe Bus Error|AER: .*error|IO_PAGE_FAULT|DMAR: \[DMA'
```

It does 264 copy cases, both directions, `cudaMalloc` and `cuMem`, 4 KiB to 4 GiB, every word compared, then measures
bandwidth. It moves about 1.4 TiB, so it takes 4-11 minutes depending on the PCIe links (10.4 minutes on the test
rig, where one card is on a x4 link). That is per pair: with three cards it tests the three pairs one after another
(about 12 minutes on three RTX 3090s on an X570, one of them behind the chipset). The full report goes to
`/var/lib/geforce-dynbar1-p2p/reports/<time>/report.txt`, and the PASS is recorded in
`/var/lib/geforce-dynbar1-p2p/integrity-pass`. That file keeps every PASS ever recorded on the machine;
`p2p-enable.sh` (step 16) counts only a PASS of this build made after it was built, and prints the one it counts.

Result on the test rig (one card in a B550 chipset slot, PCIe 3.0 x4; run with driver 615.71.09):

```
cudaDeviceCanAccessPeer: A->B 1, B->A 1; P2P access attribute: A->B 1, B->A 1
bandwidth (cudaMemcpyPeerAsync, 256 MiB x 20, contents checked): A->B 3.27 GB/s, B->A 2.96 GB/s, both ways at once 5.53 GB/s
RESULT PASS 0000:04:00.0 0000:2b:00.0 max-mib 4096 cases 264 transfers 2112 copied 1403.6 GiB
ALL PASS
```

The output also counts the pairs, `integrity: 1 pair(s) tested, 0 skipped, 0 not run (no peer access)`, and a run that
tests no pair ends in a `FAIL` line instead of `ALL PASS` (both since fork commit `21f0c27`). A `SKIP` or `NOT RUN`
line for your pair means it was not tested: the script names the reason.

<details>
<summary><b>Two different chips (Turing, RTX 30 or RTX 50 cards, such as an RTX 3060 with an RTX 3090): a shim for CUDA</b></summary>

#### T5. CUDA, and the integrity test

This gets CUDA to accept a pair of two different chips of one generation, such as an RTX 2060 with a GTX 1650 SUPER
or an RTX 3060 with an RTX 3090, and then runs the integrity test on it. `which-setup.py` names such a pair (`the chip
shim for two different ... chips`). Two identical chips need none of it. See which case is yours:

```bash
~/how-to-enable-p2p-on-nvidia-gpus/tools/p2p_access
```

Two identical chips should print `YES` here: go straight to the integrity test below, without the shim.

A pair of **different** chips prints `NO` although the driver says `OK`: NVIDIA's CUDA library refuses the pair. The
way around it is [the shim](glossary.md#the-shim-the-patched-copy-of-libcuda).
[`tools/turing/chipid-shim.c`](../tools/turing/chipid-shim.c) is a small preload library that rewrites one answer of
the driver inside one process, so libcuda sees one chip. It changes nothing in the kernel, the driver or the GPUs, and
does nothing unless you set `P2P_CHIP_IMPL_MAP=ARCH:FROM:TO`. Build it and look up your values:

```bash
cd ~/how-to-enable-p2p-on-nvidia-gpus/tools/turing
gcc -O2 -shared -fPIC chipid-shim.c -o libchipid-shim.so -ldl
P2P_CHIP_IMPL_VERBOSE=1 LD_PRELOAD=$PWD/libchipid-shim.so ../p2p_access
```

```
chipid-shim: GPU object 0x5c000003 architecture 0x160 implementation 0x4
chipid-shim: GPU object 0x5c00000a architecture 0x160 implementation 0x8
GPU 0 -> GPU 1: NO
```

Map one implementation to the other (here TU116 `0x8` to TU104 `0x4`) and check again:

```bash
P2P_CHIP_IMPL_MAP=0x160:0x8:0x4 LD_PRELOAD=$PWD/libchipid-shim.so ../p2p_access
```

Expected: `YES` both ways.

**Two different RTX 50 chips needed it too**, in an outside report. An RTX 5070 Ti and an RTX 5060 Ti printed `NO`
both ways while the driver said `OK`, the same as two different Turing chips. The reported values: architecture
`0x1b0` (Blackwell) for both, implementation `0x3` (GB203) for the RTX 5070 Ti and `0x6` (GB206) for the RTX 5060 Ti.
With `P2P_CHIP_IMPL_MAP=0x1b0:0x6:0x3` `p2p_access` printed `YES` both ways, and `tools/p2p_patterns` found every
copy right. That pair ran NVIDIA's own driver 620.85.02, so the integrity test below, which needs this guide's patched
driver, was not run there
([the report](../reports/ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md)).

**Two different RTX 30 chips needed it too**, in an outside report: an RTX 3060 on the GA106 chip and two on the
GA104. Without the shim CUDA paired only the two GA104 cards. The reported values: architecture `0x170` (Ampere),
implementation `0x6` for the GA106 and `0x4` for the GA104. With `P2P_CHIP_IMPL_MAP=0x170:0x6:0x4` CUDA paired every
card, and the integrity test passed on all three pairs, both mixed ones included, on this guide's patched driver
620.73.04 ([the report](../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md)). A program with one process per card, such as PyTorch
with NCCL, needs the shim loaded into each process.

**An RTX 3060 with an RTX 3090 needs it as well**, on my test rig: implementation `0x6` for the RTX 3060 (GA106) and
`0x2` for the RTX 3090 (GA102). With `P2P_CHIP_IMPL_MAP=0x170:0x6:0x2` and the RTX 3060 opted in (`P2P_ENABLE=1` in
step 13), CUDA paired them and the integrity test passed, 264 cases
([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)). The RTX 3060 then needs
its opt-in for every boot ([step 16](#cards-that-need-the-opt-in)).

**`which-setup.py` does not load the shim.** For a pair of two different chips its line `CUDA P2P now` says `no`
even when the shim gives CUDA peer access. Check such a pair with `p2p_access` and the shim, as above.

Now the real test, with the shim (or without it, for two identical chips). Put your own map from above into `MAP`;
the one below is the RTX 2060 + GTX 1650 SUPER's:

```bash
cd ~/geforce-dynbar1-p2p
MAP=0x160:0x8:0x4   # yours from above; an RTX 3060 + RTX 3090: 0x170:0x6:0x2
sudo env P2P_CHIP_IMPL_MAP=$MAP LD_PRELOAD=$HOME/how-to-enable-p2p-on-nvidia-gpus/tools/turing/libchipid-shim.so contrib/p2p-check.sh --integrity
```

The last line must be `ALL PASS`. An RTX 3060 + RTX 3090 (the RTX 3090 in a x4 chipset slot) ran it in 10.5 minutes:
264 cases, 3.28 / 2.92 GB/s one way, 5.47 GB/s both ways at once. Cards with 4 GB skip the 4 GB sizes
(`skip malloc 4 GiB: ... MiB free`), so the run has 240 cases instead of 264. The end of the Turing test rig's run
after T6 (step 16), in the boot setup:

```
skip malloc 4 GiB: 5655 MiB free on A, 3654 MiB on B
skip cumem  4 GiB: 5655 MiB free on A, 3654 MiB on B
bandwidth (cudaMemcpyPeerAsync, 256 MiB x 20, contents checked): A->B 3.28 GB/s, B->A 2.93 GB/s, both ways at once 5.49 GB/s
RESULT PASS 0000:04:00.0 0000:2b:00.0 max-mib 4096 cases 240 transfers 1920 copied 636.0 GiB
PASS integrity 0000:04:00.0 <-> 0000:2b:00.0 (max-mib 4096, 240 cases)
note: a run below --max-mib 4096 (264 cases) does not count for p2p-enable.sh
```

The run on the trial load before it passed the same way (3.28 / 2.95 / 5.52 GB/s). Each took just under 5 minutes,
and the kernel log had no Xid, [AER](glossary.md#aer) or DMAR errors. The note in the last line is why T6 needs
`--skip-integrity`.

**The shim is a workaround, not a fix.** libcuda may use the chip implementation for more than this check. On the
test rig the integrity test, `p2pBandwidthLatencyTest`, `nvbandwidth` and NCCL all ran clean with it, but that is one
pair. Use it only for the programs that need P2P, never in `/etc/ld.so.preload`, and repeat the integrity test after
any driver update.

**Why CUDA says `NO` without it.** The kernel driver really does report P2P as supported: traced on the test rig, its
capability answer to CUDA was `0x2043` (reads, writes, PCIe, PCIe-BAR1) for both directions. But NVIDIA's closed CUDA
library, libcuda, refuses peer access between GPUs whose chip *implementation* differs. It reads that from each GPU
through the driver call `MC_GET_ARCH_INFO`: architecture `0x160` (Turing) for both, implementation `0x4` (TU104) for
the RTX 2060 and `0x8` (TU116) for the GTX 1650 SUPER. That is the one answer the shim rewrites.

</details>

<details>
<summary><b>Two generations (Turing + Ampere): CUDA peer access through a patched copy of libcuda</b></summary>

#### M2. Patch a copy of libcuda

This makes a copy of NVIDIA's CUDA library, `libcuda`, that accepts a pair of two generations. The library the system
uses stays as it is. [aikitoria's fork](https://github.com/aikitoria/open-gpu-kernel-modules) of the open driver ships
a script that patches `libcuda` for P2P between generations. It is a pinned submodule of this repository:

```bash
cd ~/how-to-enable-p2p-on-nvidia-gpus
git submodule update --init tools/aikitoria-open-gpu-kernel-modules
```

Patch a **copy**, never the system library:

```bash
mkdir -p ~/libcuda-p2p
cp "$(readlink -f /usr/lib/x86_64-linux-gnu/libcuda.so.1)" ~/libcuda-p2p/libcuda.so.1
python3 ~/how-to-enable-p2p-on-nvidia-gpus/tools/aikitoria-open-gpu-kernel-modules/patch-libcuda-p2p.py ~/libcuda-p2p/libcuda.so.1
```

Expected (620.73.04):

```
applied: shared peer predicate at 0x36867e
applied: peer-device selection at 0x4fc034
applied: inlined peer predicate at 0x1884bb5
```

A program uses the copy only when you start it with `LD_LIBRARY_PATH=~/libcuda-p2p`. Everything else keeps the
system library. This is a modified NVIDIA binary: use it only on your own machine, and patch a new copy after every
driver update (the script refuses when a pattern no longer matches).

What the script changes: it finds three comparisons in `libcuda` (the GPU code at offset `0xc50` of two devices,
equal or one of a few allowed pairs) and makes each branch that says "compatible" unconditional (two `je` become
`jmp`, one near `je` becomes `nop; jmp` to the same place), so every pair counts as compatible. It refuses if a
pattern is not found exactly once. Written for driver 620.85.02, its three patterns match Ubuntu's 620.73.04 too
(checked 2026-12-11 on a copy, 4 bytes changed). That run had no two-generation pair: on 620 this route has not yet
been run end to end; the results above ran on 615.71.09 with the script's 615 version, whose four patterns do not
match 620.

#### M3. Check peer access

This shows that CUDA accepts the pair once a program uses the copy:

```bash
~/how-to-enable-p2p-on-nvidia-gpus/tools/p2p_access
LD_LIBRARY_PATH=~/libcuda-p2p ~/how-to-enable-p2p-on-nvidia-gpus/tools/p2p_access
```

Expected: `NO` both ways with the system library, `YES` both ways with the copy.

#### M4. Integrity test

This proves that the data arrives between the two cards. `p2p-check.sh --integrity` skips a pair it calls unsupported
(`SKIP`, then `FAIL integrity: no pair was tested`), so run the test itself, with the copy:

```bash
cd ~/geforce-dynbar1-p2p/contrib/integrity
[ -x p2p-integrity ] || ./build.sh
LD_LIBRARY_PATH=~/libcuda-p2p ./p2p-integrity --pair 0000:04:00.0 0000:2b:00.0 --max-mib 4096
```

Use your own two addresses. It runs as your normal user. The last line must be `RESULT PASS`. On the test rig, in 10.5
minutes:

```
cudaDeviceCanAccessPeer: A->B 1, B->A 1; P2P access attribute: A->B 1, B->A 1
bandwidth (cudaMemcpyPeerAsync, 256 MiB x 20, contents checked): A->B 3.28 GB/s, B->A 2.93 GB/s, both ways at once 5.49 GB/s
RESULT PASS 0000:04:00.0 0000:2b:00.0 max-mib 4096 cases 264 transfers 2112 copied 1403.6 GiB
```

Check the kernel log afterwards with step 14's `dmesg` line: it must print nothing (boot lines such as
`AER: enabled with IRQ ...` do not count).

</details>

## 15. Quick checks with the test programs

This step shows P2P from a program's side: CUDA grants peer access now, and you see the speed between your cards. It
then gives the settings your own programs need to use it. From the guide checkout of step 6:

```bash
cd ~/how-to-enable-p2p-on-nvidia-gpus
./tools/p2p_access
```

```bash
./tools/p2p_bandwidth
```

```bash
./tools/pcie_bandwidth
```

```bash
python3 tools/which-setup.py --test
```

`p2p_access` must print `YES` both ways, and `p2p_bandwidth` reports GPU0 <-> GPU1 GB/s. `pcie_bandwidth` shows the
speed of each card's own link to the machine. A card behind the chipset is visibly slower, and that card caps the P2P
bandwidth. On the test rig GPU0 (B550 chipset slot) does about 3 GB/s to system RAM, GPU1 (CPU x16 slot) about
26 GB/s, and P2P runs at about 3.27 / 2.97 GB/s, the same as step 14 within run-to-run noise.

`which-setup.py --test` sums the setup up: every step it can see `[done]`, "CUDA P2P now: yes" for every pair, and its
copy check (64 MiB each way, every byte compared) "every byte right" in both directions. On three RTX 3090s with this
driver: 13.1 GB/s between the two cards on CPU lanes, 6.6 GB/s with the one behind the chipset. A quick check, not
step 14's integrity test.

**A pair of two different chips (box T5)** sees P2P only through the shim. As written above, `p2p_access` prints `NO`
and `p2p_bandwidth` exits with status 1, as they should. Run both with the shim's two variables, `MAP` as in T5:

```bash
P2P_CHIP_IMPL_MAP=$MAP LD_PRELOAD=$PWD/tools/turing/libchipid-shim.so ./tools/p2p_access
```

```bash
P2P_CHIP_IMPL_MAP=$MAP LD_PRELOAD=$PWD/tools/turing/libchipid-shim.so ./tools/p2p_bandwidth
```

Expected: `YES` both ways, and GB/s like step 14's (RTX 3060 + RTX 3090: about 3.28 / 2.92). `which-setup.py --test`
does not load the shim: for such a pair it keeps `CUDA P2P now: no` and `[to do] the chip shim`, and runs no copy
check. That is expected; step 14's integrity test through the shim is the check that counts.

### NCCL: two settings for your programs

These two settings let your programs get the most out of P2P. PyTorch, vLLM and llama.cpp built with NCCL send their
data between the cards through NCCL, which now takes P2P (`NCCL_DEBUG=INFO` says `via P2P`). Two environment variables
decide how well, set in the shell or service that starts the program. `python3 tools/which-setup.py` prints the ones
that fit your machine:

- **Two RTX 30 cards in the CPU slots of an AMD desktop board: try `export NCCL_P2P_READ_ENABLE=1`, and measure.**
  NCCL then has each card read from the other instead of writing into it. On two RTX 3090s on CPU lanes of an AMD
  X570 that made vLLM's prompts and GPT training about 6 % faster and large [all-reduces](glossary.md#all-reduce)
  19 % faster, every result the same
  ([troubleshooting](troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)).
  An all-reduce is the exchange in which the cards add up their partial results after each layer.
  **It is one board's result, not a rule.** Two readers set it with every card on CPU lanes, and llama.cpp read
  prompts more slowly on both machines: 45 % on three RTX 3090s on an EPYC server board, 15 % on two RTX 50 cards.
  So time your own program with it and without it ([how](benchmarks.md#4-nccl-and-nccl-tests)).
  **With a card behind the chipset, leave it off**: it applies to every pair, and through the X570's chipset it made
  large all-reduces 43 % slower. The test rig has GPU0 in the B550's chipset slot, so it stays off there.
  With RTX 30 cards only, [VRAMShare's NCCL fork](#rtx-30-cards-an-nccl-that-is-faster-over-p2p) decides this by
  itself and is faster still; `which-setup.py` names it first for such a set.
- **An Intel CPU, or three or more cards on an AMD CPU:** NCCL goes through system RAM despite P2P until
  `NCCL_P2P_LEVEL` allows it: [`PHB`](glossary.md#phb-sys-node-pix-nv2) on Intel, `PHB` or `SYS` with three cards on
  one AMD socket ([troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).

One more thing to know for vLLM and PyTorch: an NCCL started while the cards were idle can stay up to 2.4 times slower
on mid-sized calls for the whole run. If one start is fast and the next is slower with nothing changed, see
[troubleshooting](troubleshooting.md#nccl-slower-in-some-starts-than-in-others-the-cards-were-idle-when-it-started):
NVIDIA's NCCL does this, and an NCCL that avoids it is one download. llama.cpp is not affected.

### RTX 30 cards: an NCCL that is faster over P2P

With RTX 30 cards only (RTX 3060 to 3090), [VRAMShare's NCCL fork](https://github.com/Cinderella-Man/vramshare/blob/main/docs/nccl.md#faster-over-cuda-p2p-rtx-30-cards-on-one-machine)
is faster than NVIDIA's NCCL over P2P, with nothing to set. It needs nothing else from VRAMShare:

- **Two cards: small all-reduces 38-46 % faster.** The fork adds sums of up to 1 MiB with kernels of its own: each
  card writes its part straight into the other card's memory, and no card waits for a separate signal. On two RTX
  3090s, against NVIDIA's NCCL with this guide's settings: the smallest all-reduces 38-40 % faster, 32-128 KiB 43-46 %,
  512 KiB 22 %; llama.cpp generated 5 % faster and read prompts 1 % faster, GPT training ran 2 % faster.
  A reader's two RTX 3060s behind an AMD X570 chipset (PCIe 4.0 x4 each): llama.cpp generated 7 % faster, prompts
  level, 4 % less GPU energy per token ([report](../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_2x-rtx3060-ga104-chipset.md)).
- **Three cards: small all-reduces 40-45 % faster**; llama.cpp generation 8 % faster, prompts level. On an AMD CPU,
  from release `.7` on, it also uses P2P among three or more cards without `NCCL_P2P_LEVEL`, which NVIDIA's NCCL
  needs for that ([three cards](three-cards.md)): llama.cpp's prompts 1,690-1,710 against 1,354-1,363 tokens/s on three
  RTX 3090s without the setting.
- **It chooses reading for you**, only where every pair of cards sits on one host bridge of an AMD CPU at PCIe 4.0
  x8 or better: two cards in the CPU slots of a desktop board, not the cards of a server board that sit on separate
  root complexes. A value you set for `NCCL_P2P_READ_ENABLE` still wins, so the settings above stay right with it.
- **vLLM: keep vLLM's own all-reduce on**, with the fork under it: 2-5 % faster generation at batch 32 to 256 and
  prompts 9 % faster than vLLM as installed.

With a Tesla V100, a Turing or an Ada card in the set, the fork makes NVIDIA's choices over P2P. It needs x86_64 Linux
with glibc 2.35 or newer (Ubuntu 22.04+, Debian 12+) and the Vulkan loader (`sudo apt install libvulkan1`). Like this
guide, it is experimental.

```bash
R=https://github.com/Cinderella-Man/nccl-vramshare/releases/download/v2.32.7-vramshare.8
A=nccl-vramshare-2.32.7-41ee28f-cuda13.5-x86_64    # the CUDA 13 build: driver 580 or newer
wget $R/$A.tar.xz $R/SHA256SUMS
sha256sum -c --ignore-missing SHA256SUMS
tar xf $A.tar.xz
export LD_PRELOAD=$PWD/$A/lib/libnccl.so.2          # PyTorch
export VLLM_NCCL_SO_PATH=$LD_PRELOAD                # vLLM: this as well
```

For llama.cpp, build it against the fork: `-DNCCL_ROOT=$PWD/$A` in the next step.

Expected, with `NCCL_DEBUG=INFO`: `NCCL version 2.32.7`, the connections `via P2P` as before, and lines that start
with `VRAMShare fork:`. On two RTX 3090s two of them say `one-shot all-reduce for 2 ranks over CUDA P2P from 8 to
196608 bytes, LL128 lines` and `one-shot all-reduce over CUDA P2P from 12288 to 1048576 bytes`. If `sha256sum` does not print `OK`, download again. To go back, unset `LD_PRELOAD` and `VLLM_NCCL_SO_PATH`.

If a wrong result or a hang appears with the fork, run once with `NCCL_VRAMSHARE=0` (fork releases after `.7`), the
same in every process: it gives every fork setting NVIDIA's value, from the same library. If the
problem goes away, the fork's change is the cause. `NCCL_ALGO` or `NCCL_PROTO`, the usual way to rule out a path, also
turn the fork's one-shots off in those releases (`NCCL_VRAMSHARE_ONESHOT=1` keeps them).

### llama.cpp: build it with NCCL

For one model split across several cards (llama.cpp's
[tensor parallelism](glossary.md#tensor-parallel-tensor-split-layer-split), `-sm tensor`), build llama.cpp with NCCL.
The gains measured with P2P in llama.cpp came through NCCL. How much NCCL itself adds over a llama.cpp built without
it, and why three cards gain far more from it than two: [llama-cpp.md](llama-cpp.md).

1. **NCCL**: with RTX 30 cards, [the fork above](#rtx-30-cards-an-nccl-that-is-faster-over-p2p). Otherwise install
   NVIDIA's packages, or build it ([NVIDIA/nccl](https://github.com/NVIDIA/nccl):
   `make src.build NVCC_GENCODE="-gencode=arch=compute_86,code=sm_86"` with your cards' compute capabilities). A
   Tesla V100 needs a CUDA 12 toolkit and an NCCL built with it: CUDA 13 dropped Volta.
2. **llama.cpp**: `cmake -B build -DGGML_CUDA=ON -DNCCL_ROOT=<nccl>/build` (NCCL is on by default,
   `GGML_CUDA_NCCL=ON`). CMake must print `Found NCCL`; when it finds none it builds without, saying only
   `NCCL not found, performance for multiple CUDA GPUs will be suboptimal`.
3. **Run with `-sm tensor`.** On Linux llama.cpp then adds up through NCCL by default (`GGML_CUDA_ALLREDUCE` picks
   another way). With P2P on an AMD CPU and three or more cards, NCCL needs `NCCL_P2P_LEVEL=PHB` (one socket) or `SYS`
   ([troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)). Leave
   `NCCL_P2P_READ_ENABLE` unset for llama.cpp unless you have timed it: on two readers' machines with every card on
   CPU lanes it made prompts 15 % and 45 % slower, and with a card behind the chipset large exchanges were 43 % slower
   ([troubleshooting](troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1));
   on an RTX 3060 + RTX 3090 with the RTX 3090 behind the chipset it cost llama.cpp 40-45 % of prompt speed. Leave
   `NCCL_P2P_USE_CUDA_MEMCPY` unset too: there llama.cpp hung at its first exchange with it
   ([troubleshooting](troubleshooting.md#nccl-hangs-at-the-first-exchange-with-nccl_p2p_use_cuda_memcpy1)).
   **Cards with different amounts of memory need `-ts` too**: `-sm tensor` gives every card an equal share of each
   layer (the default layer split divides by free memory instead), so the smaller card fills up first, and llama.cpp's
   automatic fit (`--fit`, on by default in `llama-server`) does not handle `-sm tensor`. Split by memory, in the order
   llama.cpp lists the devices when it starts: `-ts 12/8` for a 12 GB card first and an 8 GB card second (`llama-bench`
   separates the numbers with `/`, `llama-server` with `,`). An outside report with an RTX 3060 12 GB and an RTX 2070
   8 GB ran out of memory on the 8 GB card with Qwen3-30B-A3B (17.3 GiB) at the even split
   ([#6](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/6)); a split by memory was not
   tried there.
   **Which split for which job**: on an RTX 3060 + RTX 3090, llama.cpp's default layer split read long prompts 1.7-1.8
   times as fast as tensor split, and `-sm tensor -ts 3/1` (the RTX 3090 taking three quarters) answered a chat 47-57 %
   faster than layer split. With P2P the even split was the slowest of all
   ([llama-cpp.md](llama-cpp.md#two-different-cards-which-split-for-which-job)).

NCCL matters most from three cards on. With two cards llama.cpp's own two-card all-reduce comes close (two RTX 3090s
on CPU lanes, tokens per second, [prompt](glossary.md#prompt-processing-and-generation) 2048 / generation:
1,668 / 42.8 without NCCL, 1,818 / 42.1 with NCCL and P2P). And only `-sm tensor` uses it: llama.cpp's default layer
split passes each card's output to the next and adds nothing up.

How much it gains, and llama.cpp-vramshare's tensor-parallel changes: [llama-cpp.md](llama-cpp.md).

<details>
<summary><b>Turing cards: using it</b></summary>

#### Using it

This is how your programs get P2P on a pair of two different Turing chips: start every CUDA program that should use
P2P with the shim's two variables, for example:

```bash
P2P_CHIP_IMPL_MAP=0x160:0x8:0x4 LD_PRELOAD=$HOME/how-to-enable-p2p-on-nvidia-gpus/tools/turing/libchipid-shim.so python3 your_script.py
```

Two identical chips need neither of the two variables.

NCCL picks `via P2P/direct` by itself once CUDA offers peer access (on an Intel CPU only with `NCCL_P2P_LEVEL=PHB`:
[troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)). `NCCL_P2P_READ_ENABLE=1`
(each card reads from the other instead of writing into it) was about 6 % faster on two RTX 3090s on one AMD board
and slower on two readers' machines
([troubleshooting](troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)).
It was not measured on Turing cards: set it only if your own timing says so. With a card behind the chipset, as GPU0
on this test rig, leave it off (43 % slower there).

**llama.cpp** uses peer access only with `GGML_CUDA_P2P=1` (checked at llama.cpp `52975342`), or through NCCL when it
was built with NCCL (CMake prints `NCCL not found` otherwise).

**Three or more cards:** `GGML_CUDA_P2P=1` gives every card access to all memory of every other card. Up to fork
commit `25c929e` the patched driver then let each card map only about one card's BAR1 of the others' memory in total:
with four RTX 2080 Ti, about 5.3 of 11 GB per card
([troubleshooting](troubleshooting.md#three-or-more-cards-cudamalloc-runs-out-of-memory-with-peer-access-between-all-of-them)).
From fork commit `b70b69c` on, which the pinned build includes, the driver counts per other card instead, which lifts
that (checked on three RTX 3090s, [the two builds compared](../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md)).
llama.cpp built with NCCL, without `GGML_CUDA_P2P`, does not run into it with any build. With three or more cards,
build llama.cpp with NCCL first. That gave about 4 times the prompt speed on three RTX 3090s even through system
RAM: without NCCL llama.cpp has an all-reduce of its own for exactly two cards and falls back to generic copies with
three or more ([three-cards.md](three-cards.md#llamacpp-build-it-with-nccl)).

<a id="vllm-and-its-own-all-reduce"></a>
**vLLM: its own all-reduce depends on your slots.** After every layer vLLM adds up the cards' results with a kernel of
its own, its [custom all-reduce](glossary.md#vllms-own-all-reduce-custom-all-reduce). vLLM switches it on whenever
CUDA offers P2P. In that kernel both cards read each other's memory at once, and some boards cannot take that.

- **Two identical cards, both on CPU lanes: leave it on.** On two RTX 3090s on an X570's CPU lanes it ran clean in
  every run. Against a start in which NCCL ran at its usual speed it made one chat 10 % faster and 32 or more chats
  at once 26 to 36 % faster; NCCL's P2P alone gave 4 to 13 %
  ([the numbers](../benchmarks/vllm/README.md#two-rtx-3090s-on-an-x570-cpu-lanes-vllms-own-all-reduce-works)). Other
  boards are untested: run the [pattern test](troubleshooting.md#the-machine-resets-data-fabric-sync-flood) once
  before you rely on it, with your work saved. On a board that cannot take it, the test resets the machine; if it
  ends with `DATA OK`, leave vLLM's default.
- **A card in a chipset slot, or two different chips: pass `--disable-custom-all-reduce`.** On the test rig, vLLM's
  custom all-reduce reset the whole machine with an "uncorrected error caused a data fabric sync flood event". The
  trigger is both GPUs' kernels reading each other's memory at the same time, which
  [`tools/p2p_patterns.cu`](../tools/p2p_patterns.cu) reproduces without vLLM
  ([troubleshooting](troubleshooting.md#the-machine-resets-data-fabric-sync-flood)). It may come from this pair being
  two different chips that run through the shim above, or from GPU0 sitting behind the chipset; an outside report
  with identical cards on an Intel board points to the chipset. A second reset on this board needed no shim: the
  [copy engines](glossary.md#copy-engine) of an RTX 3090 behind the chipset and this RTX 2060 on CPU lanes reading
  each other's memory at once through Vulkan (memory sharing rather than P2P, one run). A pair of identical Turing
  cards has not been tested. vLLM with NCCL's P2P ran clean for an hour. The end-to-end numbers:
  [benchmarks/vllm](../benchmarks/vllm/README.md). An RTX 3060 on CPU lanes with an RTX 3090 behind the same chipset,
  two chips through the shim, passed the pattern test, and vLLM's own all-reduce ran there without a reset. It served
  32 chats 17 % slower than NCCL over P2P, so pass the setting there too
  ([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)).

</details>

<details>
<summary><b>Two generations: NCCL, PyTorch and vLLM with the patched copy</b></summary>

#### M5. NCCL, PyTorch, vLLM

This is how your programs get P2P on a pair of two generations. Start them with `LD_LIBRARY_PATH=~/libcuda-p2p` and
NCCL picks P2P by itself. Build NCCL and `nccl-tests` for both architectures, as in
[benchmarks.md](benchmarks.md#4-nccl-and-nccl-tests) but with two `-gencode` entries:

```bash
cd ~/how-to-enable-p2p-on-nvidia-gpus/tools
GEN="-gencode=arch=compute_75,code=sm_75 -gencode=arch=compute_86,code=sm_86"
make -C nccl clean && make -C nccl -j"$(nproc)" src.build NVCC_GENCODE="$GEN"
make -C nccl-tests clean && make -C nccl-tests -j"$(nproc)" MPI=0 NCCL_HOME="$PWD/nccl/build" NVCC_GENCODE="$GEN"
```

```bash
LD_LIBRARY_PATH=~/libcuda-p2p:$PWD/nccl/build/lib ./nccl-tests/build/all_reduce_perf -b 8 -e 1G -f 2 -g 2
```

```bash
NCCL_P2P_DISABLE=1 LD_LIBRARY_PATH=~/libcuda-p2p:$PWD/nccl/build/lib ./nccl-tests/build/all_reduce_perf -b 8 -e 1G -f 2 -g 2
```

Both runs check every result (the `#wrong` column must stay 0). With `NCCL_DEBUG=INFO` the first one logs
`via P2P/direct` ([one process](glossary.md#one-process-for-all-cards-or-one-process-per-card) drives both cards;
PyTorch's separate processes log `via P2P/CUMEM`), the second `via SHM/direct`, which is the route through system RAM.
On an Intel CPU the first one goes `via SHM` too unless `NCCL_P2P_LEVEL=PHB` is set
([troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).

`NCCL_P2P_READ_ENABLE=1` (each card reads from the other instead of writing) was about 6 % faster on two RTX 3090s
on one AMD board and slower on two readers' machines
([troubleshooting](troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1);
not measured on a Turing + Ampere pair, so compare with and without); with a card behind the chipset, as on this test
rig, leave it off (43 % slower there).

On the test rig, NCCL 2.32.6, bus bandwidth:

| `all_reduce_perf` | 1 MiB | 64 MiB | 1 GiB |
|---|---|---|---|
| With the copy: `via P2P/direct` | 2.57 GB/s | 2.72 GB/s | **2.74 GB/s** |
| With the copy and `NCCL_P2P_DISABLE=1`: `via SHM/direct` | 1.75 GB/s | 1.84 GB/s | 1.92 GB/s |
| Without the copy (system `libcuda`): `via SHM/direct` | 1.75 GB/s | 1.84 GB/s | 1.91 GB/s |

Small messages gain nothing: up to 1 KiB an all-reduce takes 12-15 µs either way.

vLLM's tensor parallelism across a Turing and an Ampere card needs two settings, P2P or not: `--dtype float16` (Turing
has no bf16) and `--attention-backend TRITON_ATTN`. Otherwise vLLM picks FlashAttention from the first card, the Turing
card's worker fails ("FlashAttention only supports Ampere GPUs"), and the engine waits forever without an error. A 6 GB
Turing card may also need `--gpu-memory-utilization 0.9` to keep room for its KV cache. Seen with vLLM 0.34.0 on an RTX
2060 + RTX 3090 (2026-11-29, through system RAM and through
[VRAMShare's NCCL fork](https://github.com/Cinderella-Man/vramshare/blob/main/docs/nccl.md#one-process-per-gpu-pytorch-vllm-torchrun-mpirun));
vLLM with this guide's patched `libcuda` was not run.

</details>

### NVIDIA's benchmarks

For proper numbers, P2P off against P2P on, use NVIDIA's own tools: `p2pBandwidthLatencyTest` (CUDA samples) and
`nvbandwidth`. Both are in this repository as pinned submodules. How to fetch, build and read them, and the test rig's
results, are in [benchmarks.md](benchmarks.md). The headline on the test rig: GPU-to-GPU latency 18-20 µs ->
1-2 µs, bidirectional bandwidth 3.49 -> 5.52 GB/s. Latency is the delay before a copy to the other card starts, and
the bandwidth is with both cards sending at once.

## 16. Boot install: make it survive a reboot

This step makes the patched driver load at every boot. Steps 13-15 only swap the running driver. A reboot loads the
stock modules again. That is what happened on the test rig the first time. The upstream installer makes the patched
build the one `modprobe` resolves, for the running kernel only. But first the initramfs has to be free of NVIDIA
modules.

### 16a. Keep the NVIDIA driver out of the initramfs

This keeps the stock driver from loading first, out of the initramfs. Check whether the initramfs carries it:

```bash
sudo lsinitramfs /boot/initrd.img-$(uname -r) | grep -E '(^|/)nvidia(-drm|-modeset|-uvm|-peermem)?\.ko' || echo none
```

On a system upgraded from 24.04 (initramfs-tools) this prints `none`: go on to 16b. A **fresh 26.04 install** builds
the initramfs with dracut, whose `drm` module adds the GPU's KMS driver, so it prints the four
`updates/dkms/nvidia*.ko.zst` modules. Tell dracut to leave them out and rebuild the initramfs:

```bash
echo 'omit_drivers+=" nvidia nvidia-drm nvidia-modeset nvidia-uvm nvidia-peermem "' | sudo tee /etc/dracut.conf.d/90-omit-nvidia.conf
```

```bash
sudo update-initramfs -u -k "$(uname -r)"
```

Run the check again. It must print `none`. The setting applies to every initramfs dracut builds from now on, so new
kernels are covered too. Side effect: no early NVIDIA mode setting, so the boot splash and console switch to the
NVIDIA driver a few seconds later, once the root file system is up. Verified on the fresh 26.04.1 install: the
initramfs shrank from 130 MB to 40 MB, and the patched driver then loaded at boot.

Why it matters: if the initramfs carries the NVIDIA modules, the stock driver loads from it early in boot (about 6 s
on the test rig), before the root file system with the patched modules is even mounted. `p2p-install.sh` checks for
this and refuses with `ABORT: the initramfs carries an nvidia module`.

### Cards that need the opt-in

This makes the driver offer P2P at every boot for a card that does not offer it by default. An RTX 3080 or RTX 3090
(GA102) offers it by default: with only such cards, skip to 16b. Every other card needs its opt-in written for every
boot: an RTX 3060 and the other RTX 30 cards that are not GA102, and RTX 20 and GTX 16 cards (Turing).
`p2p-check.sh --pairs` marks them `(opt-in)`. Without this the boot loads the patched driver with P2P off for that card,
because `P2P_ENABLE=1` of step 13 lasts only for the trial load. In this order:

1. **The integrity test passed in this setup.** Step 14 (with the shim of T5 for two different chips) ended in
   `ALL PASS` on the trial load, with the opt-in (`P2P_ENABLE=1`).
2. **Write the opt-in for each opt-in card**, the command `p2p-check.sh --pairs` printed, with your card's address
   (Turing cards: T6 below instead). A GA102 card needs no entry. Dry run first:

   ```bash
   cd ~/geforce-dynbar1-p2p
   sudo contrib/p2p-enable.sh --dry-run 0000:2b:00.0
   ```

   ```bash
   sudo contrib/p2p-enable.sh --yes 0000:2b:00.0
   ```

   It adds an entry for the card (tied to its PCI ids) with `keys=RMDynBar1P2PEnable=1;` to
   `/etc/geforce-bar1-resize.conf` and rewrites the modprobe option file. Expected in its `== verify` section:
   `0000:2b:00.0: RMDynBar1P2PEnable 1 at the next load of nvidia`; and `sudo modprobe -c | grep
   NVreg_RegistryDwordsPerDevice` shows `RMDynBar1P2PEnable=1;` after that card's `RMForceStaticBar1=0;`, and a line
   `0000:2b:00.0: integrity PASS of <time> (with <the other card>) counts` names the PASS of step 14.
3. **Put udev and `nvidia-persistenced` back** ([below](#put-udev-and-nvidia-persistenced-back-to-ubuntus-defaults)),
   now and without its reboot, so that 16b's reboot is the only one. Or after 16b's reboot, with one reboot more.
4. **The install, 16b**, and its reboot.
5. **After the reboot**, 16b's checks, and the opt-in in the running driver. `sudo contrib/p2p-check.sh` prints for the
   card `RMDynBar1P2PEnable running '1' next load '1'`, and for the pair `opted in (on, GA102 + GA106:
   RMDynBar1P2PEnable=1; ...)` (your chips). A pair of two different chips gets CUDA peer access with the shim only:
   `p2p_access` prints `YES` with it, `NO` without it.

Run that way on my test rig with an RTX 3060 beside an RTX 3090, by an AI agent following this page: after the one
reboot `p2p-check.sh` ended in `SETUP OK`, the driver had loaded once, `topo -p2p r` showed `OK`, and CUDA paired the
cards through the shim
([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)).

<details>
<summary><b>Turing cards: the opt-in for every boot, with a 4 GB card</b></summary>

#### T6. Switch P2P on for every boot

This is item 2 of the list above for a Turing pair. Both cards are opt-in, so name both. Use your own two card
addresses:

```bash
cd ~/geforce-dynbar1-p2p
sudo contrib/p2p-enable.sh --dry-run --skip-integrity 0000:04:00.0 0000:2b:00.0
```

```bash
sudo contrib/p2p-enable.sh --yes --skip-integrity 0000:04:00.0 0000:2b:00.0
```

`--skip-integrity` is needed because its gate wants the full 264-case run, which a 4 GB card cannot do; the reduced
run of T5 passed. If T5's run had all 264 cases, leave `--skip-integrity` out.

Then items 3 to 5 of the list above. After the reboot `p2p-check.sh` prints
`opted in (on, TU104 + TU116: RMDynBar1P2PEnable=1; ...)` and `SETUP OK, DATA NOT CHECKED` (no data moved: the
integrity test checked the data); `nvidia-smi topo -p2p r` shows `OK`, P2P offered. With the shim, `p2p_access` prints
`YES`; without it, `NO` (as it should).

</details>

**Two generations:** that route was run as a trial load only; its boot install has not been tested.

### 16b. Install and reboot

This installs the build for the running kernel, so that the next boot loads it. Dry run first:

```bash
cd ~/geforce-dynbar1-p2p
sudo contrib/p2p-install.sh --dry-run
```

```bash
sudo contrib/p2p-install.sh --yes
```

After `--yes` the `== verify` section must show every module resolving to `updates/p2p/...`, followed by
`INSTALLED for <kernel>`. The dry run lists `modules.dep resolves: nvidia updates/dkms/nvidia.ko.zst` and so on: the
stock modules. Plain upstream prints `MISSING` there; the fork's `.ko.zst` commit fixes that.

The installer:

1. backs up to `/var/backups/p2p-modules/<time>/`,
2. copies the five modules to `/lib/modules/$(uname -r)/updates/p2p/`,
3. writes `/etc/depmod.d/p2p.conf` (an `override` per module, this kernel only) and
   `/etc/modprobe.d/zz-nvidia-p2p.conf` (`NVreg_EnableResizableBar=0`, `uvm_disable_hmm=1`),
4. runs `depmod`.

The stock DKMS modules stay where they are. Other kernels still boot stock. It refuses if the initramfs carries an
nvidia module (see 16a), and if a depmod.d file read after its own overrides one of the five modules, as VRAMShare's
boot install does for `nvidia-drm`
([troubleshooting](troubleshooting.md#p2p-installsh-refuses-etcdepmoddzz-vramshareconf-overrides-nvidia-drm)).

```bash
sudo reboot
```

After the reboot:

```bash
cd ~/geforce-dynbar1-p2p && sudo contrib/p2p-check.sh
```

The exit status is the number of FAIL lines. It must be 0 and the last line `SETUP OK, DATA NOT CHECKED: ...`: this
check moves no data, it shows that the boot loaded the build and the driver offers P2P where it should (`ALL PASS`
comes only from `--integrity`, step 14). Then run the srcversion loop from step 13, `nvidia-smi topo -p2p r`, and
`~/how-to-enable-p2p-on-nvidia-gpus/tools/p2p_access` again. `sudo dmesg | grep -c 'loading NVIDIA UNIX'` must now be
`1`: the patched build is loaded at boot, and nothing is swapped.

### Put udev and nvidia-persistenced back to Ubuntu's defaults

This undoes the two changes of step 12, which the installed driver no longer needs. With the boot install in place
nothing is swapped at runtime, so the udev override (12a) and the masked persistenced (12b) are only needed for
**live** swaps (`p2p-load.sh`, `p2p-rollback.sh`, `p2p-fallback.sh --live`). Undo both and reboot:

```bash
sudo rm /etc/udev/rules.d/71-nvidia.rules && sudo udevadm control --reload-rules
```

```bash
sudo systemctl unmask nvidia-persistenced
```

```bash
sudo reboot
```

Verified on the test rig, with driver 615.71.09. After this reboot the patched build still loaded at boot, `nvidia-persistenced` ran next to
it, the desktop came up on the patched driver, `p2p-check.sh` had no FAIL line, and the full integrity test ended in
`ALL PASS`. Redo step 12 before any future live swap.

**One reboot instead of two.** Both are needed only while a driver is swapped by hand. You can put them back right
after the trial load and the integrity test (steps 13-14), before 16b: then 16b's reboot is the only one, and the
patched build loads at boot next to Ubuntu's own rules. Done that way on three RTX 3090s on an X570 on 2026-11-30
(after the reboot `p2p-check.sh` exit 0, `SETUP OK`, the driver loaded once, `nvidia-persistenced` and the desktop
running), and on an RTX 3060 + RTX 3090 with the opt-in on 2026-12-18 (the same checks). With a card that needs the
opt-in, `p2p-enable.sh` comes first ([the list above](#cards-that-need-the-opt-in)).

<a id="16c-drmshare-too-one-build-one-install"></a>
### 16c. VRAMShare too: one build, one install

This gives you CUDA P2P and the memory sharing of [VRAMShare](https://github.com/Cinderella-Man/vramshare) together;
skip it if you do not use VRAMShare. To have both at every boot, put VRAMShare's change into this build before 16b, so
that one boot install owns all five modules. Do not install VRAMShare's own boot tool (`vramshare-boot`) beside it:
both override `nvidia-drm` for the kernel, and each refuses the other.

1. VRAMShare's change: three files of `nvidia-drm`, its `scripts/boot/peer-vidmem-dmabuf-615.diff` (written for 615,
   and the same file applies to 620.73.04). The file's header says `patch -p2`, which is for the driver source in
   `/usr/src`; at the root of this tree it is `-p1`:

   ```bash
   cd ~/geforce-dynbar1-p2p
   curl -fLO https://raw.githubusercontent.com/Cinderella-Man/vramshare/0c04fb4bc142c5073b75abb69d51b59b30b3289b/scripts/boot/peer-vidmem-dmabuf-615.diff
   ```

   ```bash
   sha256sum peer-vidmem-dmabuf-615.diff && patch -p1 < peer-vidmem-dmabuf-615.diff
   ```

   Expected: `256558d2172d7932...` and three `patching file kernel-open/nvidia-drm/...` lines; on 620.73.04 the first
   also says `Hunk #1 succeeded at 763 (offset -10 lines)`, which is fine.
2. Build again (step 10) and record the new sums:

   ```bash
   make modules -j"$(nproc)" && (cd kernel-open && sha256sum nvidia*.ko > SHA256SUMS)
   ```

   ```bash
   modinfo -p kernel-open/nvidia-drm.ko | grep peer_vidmem_dmabuf
   ```

   It must print the option.
3. Its option at every boot (the stock `nvidia-drm` ignores it):

   ```bash
   echo 'options nvidia-drm peer_vidmem_dmabuf=1' | sudo tee /etc/modprobe.d/vramshare.conf
   ```

   A machine that still has `/etc/modprobe.d/drmshare.conf` from an older setup: that file keeps working (modprobe
   reads every `.conf` there). Leave it, or rename it to `vramshare.conf`.

4. Steps 13-14 with this build, then 16a and 16b. `p2p-load.sh` loads `nvidia-drm` without the option, so VRAMShare is
   off during the trial; the boot's `modprobe` reads it. After the reboot, besides 16b's checks:

   ```bash
   sudo cat /sys/module/nvidia_drm/parameters/peer_vidmem_dmabuf
   ```

   It must print `Y`.
5. **A program that uses VRAMShare needs the GPUs' render nodes** (`/dev/dri/renderD*`, group `render`, mode 0660):
   add its user to the group (`sudo usermod -aG render $USER`, then log in again), and give a systemd service
   `SupplementaryGroups=render`. Without it the NCCL fork sends every pair through system RAM. It says so in a WARN
   line (shown only with `NCCL_DEBUG` set) and, from release `v2.32.7-drmshare.2`, once on standard error. While such a
   program runs, `sudo cat /sys/kernel/debug/dma_buf/bufinfo` lists VRAMShare's buffers, exported by `nvidia_drm` (the
   NCCL fork's are 16 MiB, one per pair and direction; a desktop's own screen buffers are listed there too).
6. A new kernel (step 17): the change stays in the tree, so the rebuild there includes it.

Why one build: VRAMShare (memory sharing between GPUs through a [dma-buf](glossary.md#dma-buf); the NCCL fork's
VRAMShare transport uses it) changes `nvidia-drm` only, the one module this patch leaves as NVIDIA wrote it.

Verified on 2026-11-30 on three RTX 3090s on an AMD X570 (two on CPU lanes, one behind the chipset), Ubuntu 26.04.1,
kernel 7.0.0-44: the build at `85929ec` with VRAMShare's change, loaded by hand with the boot's options, the integrity
test `ALL PASS` on all three pairs; then the install and one reboot: geforce-bar1-resize enlarged all three cards, the
build loaded once from `updates/p2p` with `peer_vidmem_dmabuf` `Y`, `p2p-check.sh` `SETUP OK`, `topo -p2p r` `OK` on
every pair. A program then used both at once: CUDA P2P stores between the cards and the NCCL fork's VRAMShare buffers.
On driver 620.73.04 the same on 2026-12-11 (kernel 7.0.0-48): the build at `cfcccdc` with VRAMShare's change, the
trial load, `ALL PASS` on all three pairs (the same bandwidth as on 615: 6.60 GB/s each way between the chipset card
and a CPU-lane card, 13.1 GB/s between the two on CPU lanes), then the install and one reboot: the build loaded once
from `updates/p2p`, `peer_vidmem_dmabuf` `Y`, `p2p-check.sh` `SETUP OK`, `topo -p2p r` `OK` on every pair, and
VRAMShare's CUDA layer check passed on it.

## 17. Kernel and driver updates

This step is for later: it brings P2P back after Ubuntu installs a new kernel, and says what a new NVIDIA driver
release means.

- **New kernel** (from `apt upgrade` / unattended-upgrades): the boot install is for one kernel. The new kernel boots
  with the stock DKMS modules: no P2P, but a working driver. To get P2P back, boot the new kernel, then:

  ```bash
  cd ~/geforce-dynbar1-p2p
  sudo env KVER=<old kernel version> contrib/p2p-fallback.sh --yes
  make clean && make modules -j"$(nproc)"
  (cd kernel-open && sha256sum nvidia*.ko > SHA256SUMS)
  sudo contrib/p2p-install.sh --yes && sudo reboot
  ```

  The first line removes the old kernel's install. `p2p-install.sh` refuses while one exists for another kernel. The
  dracut setting from 16a already keeps NVIDIA out of the new kernel's initramfs; check it with 16a's `lsinitramfs`
  line before installing. With VRAMShare's change in the tree ([16c](#16c-vramshare-too-one-build-one-install)), the
  rebuild keeps it, and `/etc/modprobe.d/vramshare.conf` stays as it is.

  **Verified on 2026-11-30** on three RTX 3090s on an X570, with the machine's second installed kernel standing in for
  the new one (7.0.0-43 beside 7.0.0-44, its stock DKMS modules already built, as a kernel update through apt builds
  them): booted once into it (`sudo grub-reboot "Advanced options for Ubuntu>Ubuntu, with Linux 7.0.0-43-generic"`),
  it ran the stock driver as described (loaded once from `updates/dkms`, `topo -p2p r` `GNS`, the stock `nvidia-drm`
  logging `unknown parameter 'peer_vidmem_dmabuf' ignored`, geforce-bar1-resize enlarging the cards as at every boot,
  `p2p-check.sh` naming every module that is not the build in a FAIL line). The five lines above took a minute; after
  the reboot the build loaded from `updates/p2p`, `topo -p2p r` `OK`, `p2p-check.sh` `SETUP OK`. Not tested: a real
  kernel update through apt.

  **Back to an older kernel, or ahead to one you have not booted yet**, without booting it first: build for it and
  install for it by name, then reboot into it.

  ```bash
  sudo env KVER=<the kernel installed now> contrib/p2p-fallback.sh --yes
  make clean && make modules -j"$(nproc)" KERNEL_UNAME=<target kernel>
  (cd kernel-open && sha256sum nvidia*.ko > SHA256SUMS)
  sudo env KVER=<target kernel> contrib/p2p-install.sh --yes
  ```

  The target needs its headers (`/lib/modules/<target kernel>/build`). Done the same day to go back to 7.0.0-44 from
  7.0.0-43: after the reboot the build loaded from `updates/p2p`, `p2p-check.sh` `SETUP OK`, and the integrity test
  `ALL PASS` on all three pairs (1,403.6 GiB copied per pair, every word compared).

- **New NVIDIA driver release**: the patch series targets 620.73.04 only. Keep the 620 packages on hold (step 3).
  Moving to another version means waiting for the patch series to be ported to it, as happened for 620.73.04.

<a id="from-61571-09-to-62073-04"></a>
### From 615.71.09 to 620.73.04

This is for a machine that runs this guide's earlier version: the fork's 615.71.09 build (commit `13533a2`) over
Ubuntu's held 615.71.09 packages. It keeps working as long as those packages stay held, but Ubuntu's archive no longer
has them, so a reinstall or a new machine gets 620.73.04 anyway. Security is a second reason to move: 620.73.04 has
NVIDIA's fix for CVE-2026-65152, a driver flaw that lets a local user without special rights change memory meant to
be read-only, and NVIDIA lists no fixed 615 version
([NVIDIA's bulletin](https://github.com/NVIDIA/product-security/blob/main/2026/5950/5950.md)). The way up, about half
an hour and two reboots:

1. Move the 615 boot install aside, so that the next boot loads the stock driver:

   ```bash
   cd ~/geforce-dynbar1-p2p
   sudo contrib/p2p-fallback.sh --yes
   ```

2. Release the 615 packages, then install 620 and remove the 615 packages in the same command (apt does not remove
   them on its own: it stops with `Unable to satisfy dependencies`). This is step 3's
   [way from another driver branch](#coming-from-another-driver-branch-580-595-), with 615. `dpkg -l` marks held
   packages `hi`, so the pattern takes both `ii` and `hi`:

   ```bash
   dpkg -l | awk '/^(ii|hi)/ && $2 ~ /615/ {print $2}' | xargs sudo apt-mark unhold
   ```

   Check: `apt-mark showhold` lists nothing with `615` in its name. Then look first, without changing anything:

   ```bash
   apt-get -s install nvidia-driver-620-open $(dpkg -l | awk '/^(ii|hi)/ && $2 ~ /615/ {print $2 "-"}')
   ```

   Every `Remv` line must be a package with `615` in its name, every `Inst` line one with `620`. Then for real:

   ```bash
   sudo apt install -y nvidia-driver-620-open $(dpkg -l | awk '/^(ii|hi)/ && $2 ~ /615/ {print $2 "-"}')
   ```

   DKMS builds the stock 620 modules for every installed kernel. Then step 3's checks with 620 and its
   [hold](#pin-the-driver-version), and reboot: the stock 620.73.04 comes up (`topo -p2p r` shows `GNS` or `NS`).
3. Steps 8 to 16 as for a new install, in a fresh clone (or `git fetch` and check out the new pin in the old one,
   after `git status` shows no local changes). The settings of steps 11b, 16a and 16c's `vramshare.conf` stay as they
   are; 11a's `contrib/config.sh` lines go into the new tree. The integrity PASSes recorded under 615.71.09 name that
   build, so step 14 runs again.

Done on 2026-12-11 on three RTX 3090s on an X570 (Ubuntu 26.04.1, kernel 7.0.0-48): 22 packages out, 21 in, the
stock 620.73.04 at the reboot, then the build at `cfcccdc` with VRAMShare's change, the trial load and the integrity
test `ALL PASS` on all three pairs.

## 18. Back to stock

This step returns the machine to NVIDIA's stock driver from the next boot on:

```bash
cd ~/geforce-dynbar1-p2p
sudo contrib/p2p-fallback.sh --yes        # next boot loads stock
sudo reboot
```

`--live` also swaps the running driver immediately (needs step 12 in place). Without a boot install,
`sudo contrib/p2p-rollback.sh --yes` swaps a hand-loaded build back to stock.

The per-card `RMForceStaticBar1=0` file (11b) is harmless for the stock driver. The test rig boots stock with it in
place. So is the dracut setting from 16a: the stock driver then simply loads from the root file system. For a fully
stock system, remove both and rebuild the initramfs:

```bash
sudo rm /etc/modprobe.d/zz-geforce-bar1-resize.conf /etc/dracut.conf.d/90-omit-nvidia.conf
sudo update-initramfs -u -k "$(uname -r)"
```

## Moved from this page

Sections that were on this page, for older links:

| Section | Now in |
|---|---|
| <a id="status-of-each-step"></a>Status of each step | [results/README.md](results/README.md#status-of-each-step) |
