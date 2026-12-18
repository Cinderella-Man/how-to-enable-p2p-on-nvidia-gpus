<a id="turing-cards-rtx-20--gtx-16-experimental"></a>
# RTX 20 and GTX 16 cards (Turing): P2P with extra steps, experimental

- **What you get:** your RTX 20 or GTX 16 cards send data straight to each other instead of through system RAM, at
  every boot: [P2P](glossary.md#p2p-peer-to-peer-peer-access). In
  [an outside report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md) four RTX 2080 Ti then
  ran llama.cpp 6 to 56 % faster on prompts and 8 to 18 % faster in generation. That was with
  [tensor split](glossary.md#tensor-parallel-tensor-split-layer-split), where every card works on every layer. Layer
  split and vLLM got no faster ([vLLM](../benchmarks/vllm/README.md) on the test rig's RTX 2060 + GTX 1650 SUPER: 1 %).
- **Who it is for:** owners of two or more RTX 20 series or GTX 16 series cards, the
  [generation](glossary.md#card-generations) NVIDIA calls Turing. Tried so far: RTX 2060, GTX 1650 SUPER, RTX 2080 Ti
  (also with 22 GB) and RTX 2070 ([the list](#turing-cards-tried-so-far)). Beside an RTX 30 card:
  [mixed-generations.md](mixed-generations.md). GTX 10 cards or older: [pascal-and-volta.md](pascal-and-volta.md).
- **What you need first:** [procedure.md](procedure.md). It has every step: follow it and open its boxes marked
  *Turing*, in steps 4b (the USB-C pre-step), 14 (a shim for two different chips), 15 (using it) and 16 (P2P on at
  every boot). This page adds why these cards need more, what the test rig's Turing cards printed at each step (T1,
  T3, T4), the undo and the results.

**Experimental.** Every piece below was verified on one pair, one board and one driver version: 615.71.09. With
620.73.04, which the procedure installs now, I have not run them yet. One reader's six RTX 2080 Ti got P2P on all
pairs with it, and a card locked under long transfers with large llama.cpp batches
([the report](../reports/xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064.md)). Run the
[integrity test](glossary.md#integrity-test), which compares every byte that crosses, on your own pair before
trusting it, and keep a way to reach the machine if it hangs.

## How it differs from RTX 30 cards

P2P on Turing GeForce cards works, but it takes more than the RTX 30 route in [procedure.md](procedure.md). The cards
need a bigger [memory window](glossary.md#bar1-the-memory-window) first: the window, BAR1 in the commands, is what the
rest of the machine sees of a card's video memory. P2P has to be switched on per card. And a pair of two *different*
chips needs a workaround for CUDA itself.

| | RTX 3080 / 3090 (GA102) | Turing |
|---|---|---|
| Memory window (BAR1) | [Resizable BAR](glossary.md#resizable-bar-above-4g-decoding) from the firmware: 16 or 32 GB | **256 MB**; the cards never got NVIDIA's Resizable BAR. Grown at every boot by [geforce-bar1-resize](https://github.com/Cinderella-Man/geforce-bar1-resize) plus a pre-step from this repository (T1-T3) |
| P2P in the patched driver | on by default | **opt-in** per card: [trial load](glossary.md#trial-load-boot-install), integrity test, then `p2p-enable.sh` (T4-T6) |
| Integrity test | full run, 264 cases | cards with 6 GB or less skip the 4 GB sizes, so `p2p-enable.sh` needs `--skip-integrity` |
| CUDA | peer access (CUDA's word for P2P) as soon as the driver offers it | for **two different chips** (here TU104 + TU116) CUDA refuses; a small preload [shim](glossary.md#the-shim-the-patched-copy-of-libcuda) gets around it (T5). Two identical chips do not need it. The same shim also served two different RTX 50 chips, an RTX 5070 Ti with an RTX 5060 Ti, in [an outside report](../reports/ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md) |

## Before you start

Check that your cards are Turing and stuck at 256 MB:

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do lspci -nns $d; sudo lspci -vv -s $d | grep -E 'Region 1:|BAR 1:'; done
```

Expected: `TU1xx` in the names, `[size=256M]` and `BAR 1: current size: 256MB, supported: 64MB 128MB 256MB`.

**Not for GTX 10 (Pascal) or older.** The patched driver is built on NVIDIA's
[open kernel modules](glossary.md#closed-driver-open-kernel-modules), and those need the GSP, a processor on the
card that came with Turing. On the test rig the driver rejected a GTX 1070 Ti with
`not supported by open nvidia.ko because it does not include the required GPU System Processor (GSP)`.
Drivers 615 and newer and CUDA 13 no longer support Pascal at all. What does work on Pascal and Volta with NVIDIA's
[stock driver](glossary.md#stock-driver-patched-driver): [pascal-and-volta.md](pascal-and-volta.md).

## T1. Install geforce-bar1-resize (pinned)

This gives each card a window as large as its memory at every boot. It is
[procedure.md step 4b](procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory), the same for every card
whose BAR1 is smaller than its memory: the pinned clone of
[geforce-bar1-resize](https://github.com/Cinderella-Man/geforce-bar1-resize), the read-only check, the install with
`DRIVER_OPTION=on`, and step 16a before the reboot. On the test rig the check ran with each card's memory size:

```bash
sudo scripts/geforce-bar1-resize check --vram 6G 0000:04:00.0
```

```bash
sudo scripts/geforce-bar1-resize check --vram 4G 0000:2b:00.0
```

Expected: each card shows six lines starting with `ok` (S1 to S6) and a `PLAN` line:
`arm 0x610 VAL=7, resize to 8192 MiB` (6 GB card) or `arm 0x610 VAL=6, resize to 4096 MiB` (4 GB card). An 8 GB card
gets `VAL=7` too, a window as large as its memory, which was enough for P2P on an RTX 2070 in an outside report.

A card behind a chipset or other PCIe switch also prints `behind a PCIe switch: yes` and a note that the plain resize
usually fails there. [T2](procedure.md#t2-add-the-usb-c-pre-step) is what makes it work, so add it before step 4b's
reboot.

## T3. Reboot and check the windows

After this reboot each card has its large window, and the driver runs with it. It is the reboot of step 4b, here
with the USB-C pre-step:

```bash
sudo reboot
```

```bash
journalctl -b -u geforce-bar1-resize --no-pager -o cat | grep -E 'gpu-usbc-off|armed and resized'
```

Expected (test rig):

```
gpu-usbc-off: removing 0000:04:00.2 (class 0x0c0330) next to GPU 0000:04:00.0
gpu-usbc-off: removing 0000:04:00.3 (class 0x0c8000) next to GPU 0000:04:00.0
gpu-usbc-off: removing 0000:2b:00.2 (class 0x0c0330) next to GPU 0000:2b:00.0
gpu-usbc-off: removing 0000:2b:00.3 (class 0x0c8000) next to GPU 0000:2b:00.0
... 0000:04:00.0 armed and resized to 8192 MiB
... 0000:2b:00.0 armed and resized to 4096 MiB
```

Then the windows themselves:

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do echo "$d $(sudo lspci -vv -s $d | grep -oE 'Region 1:.*')"; done
```

Expected: each `Region 1` is at least the card's memory (`[size=8G]`, `[size=4G]`). Then check that the driver
started on every card with the new windows:

```bash
sudo dmesg | grep -E 'RmInitAdapter failed|kbusVerifyBar2' || echo clean
```

Expected: `clean`. If it prints `kbusVerifyBar2_GM107: ... returned garbage` and `RmInitAdapter failed`, the
windows moved to addresses the CPU does not pass on to the cards, as on an Intel X79 board in an outside report:
[troubleshooting](troubleshooting.md#after-the-bar1-resize-every-card-fails-kbusverifybar2_gm107--returned-garbage).
Reboot after fixing it; do not unload the driver.

Then the pair check:

```bash
cd ~/geforce-dynbar1-p2p && contrib/p2p-check.sh --pairs
```

Expected: `untested (TU104 + TU116): run p2p-check.sh --integrity on a trial load ...`. Before T1-T3 it said
`not supported (BAR1 of ... is 256 MiB, smaller than its ... MiB of VRAM ...)`.

## T4. Trial load with P2P on

This loads the patched driver with P2P switched on for both cards, until the next reboot. Do
[procedure.md step 12](procedure.md#12-prepare-the-live-swap-stop-everything-that-reloads-the-stock-driver) first (udev
override, mask `nvidia-persistenced`, stop the desktop), then load the patched build:

```bash
cd ~/geforce-dynbar1-p2p
sudo env P2P_ENABLE=1 contrib/p2p-load.sh --yes
```

Expected: the end of its output shows `OK` in both `topo -p2p` tables, and the windows keep their size through the
driver reload. `OK` means P2P is [offered](glossary.md#offered-and-verified), not yet verified: go on with
[T5](procedure.md#t5-cuda-and-the-integrity-test) in procedure step 14.

## Undo

This takes out the Turing parts: the per-card P2P switch, the USB-C pre-step and the resize tool.

```bash
cd ~/geforce-dynbar1-p2p && sudo contrib/p2p-enable.sh --yes --undo 0000:04:00.0 0000:2b:00.0
sudo rm -r /etc/systemd/system/geforce-bar1-resize.service.d /usr/local/sbin/gpu-usbc-off
cd ~/geforce-bar1-resize && sudo ./uninstall.sh
sudo reboot
```

`uninstall.sh` removes every `RMForceStaticBar1=0` from the modprobe option file. That option gives the patched driver
the [dynamic BAR1](glossary.md#static-and-dynamic-bar1) it needs. If you swap back to RTX 30 cards, write that file
again ([procedure.md step 11b](procedure.md#11b-driver-dynamic-bar1-for-each-card-rmforcestaticbar10)).

Leaving the patched driver as well? Run [procedure.md step 18](procedure.md#18-back-to-stock) (`p2p-fallback.sh`)
**before** `uninstall.sh`: the fallback refuses to run once that option is gone
(`ABORT: restore the RMForceStaticBar1=0 option first`). On the test rig it had to be put back for a moment to finish
the switch to driver 580.

## Turing cards tried so far

| Cards | Board or slots | Outcome | Report |
|---|---|---|---|
| RTX 2060 + GTX 1650 SUPER, two different chips | B550 board: one [chipset slot](glossary.md#cpu-slot-cpu-lanes-chipset-slot), one CPU slot | works: integrity test passed twice | [below](#rtx-2060--gtx-1650-super-two-different-chips-one-in-a-chipset-slot-works) |
| Four RTX 2080 Ti, identical chips (TU102) | Intel X79 board | works with this guide: integrity test passed on all six pairs | [outside report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md) |
| Five RTX 2080 Ti 22 GB | four-socket server | copied byte-exact too, but between sockets slower than through system RAM | [outside report](../reports/4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md) |
| Six RTX 2080 Ti 22 GB, identical chips (TU102), on driver 620.73.04 | X99 board, all six behind a PEX88064 switch, three NVLink bridges | works with limits: P2P on all 15 pairs, llama.cpp a third faster than through system RAM at `-ub 768`; at `-ub 1024` a card locks; data not checked | [outside report](../reports/xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064.md) |
| RTX 2070 (TU106) + RTX 3060, a card of the next generation | X570 board | the RTX 2070 reached the RTX 3060 through [mixed-generations.md](mixed-generations.md) | [third outside report](../reports/ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md) |

As far as I could find, the test rig's pair is the first integrity-verified P2P between two different Turing chips.
Same-chip Turing P2P (RTX 2080 Ti with CMP 50HX cards, all TU102) was reported earlier with other patches:
[cmp50hx-unlock](https://github.com/xrip/cmp50hx-unlock/blob/master/docs/P2P.md).

## RTX 2060 + GTX 1650 SUPER, two different chips, one in a chipset slot (works)

**In short:** an RTX 2060 and a GTX 1650 SUPER send data straight to each other at every boot, and every byte
arrived. Two different Turing chips can be paired, with one more workaround than two identical ones.

| | |
|---|---|
| Cards | GPU0 `04:00.0`: EVGA GeForce RTX 2060, chip TU104 (`10de:1e89`), 6 GB, B550 chipset slot, PCIe 3.0 x4 |
| | GPU1 `2b:00.0`: MSI GeForce GTX 1650 SUPER, chip TU116 (`10de:2187`), 4 GB, CPU slot, PCIe 3.0 x16 |
| Board | a B550 board, GPU0 behind its chipset |
| Who, when | my test rig, 2026-11-23 |

**Result:** P2P on at every boot. The integrity test passed twice, with 240 cases and 636 GiB of byte-exact copies
each time. The benchmarks match the RTX 3090 and 3080 pairs in the same slots
([results](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset.md)).

**On the way:**

- The windows were stuck at 256 MB, and the resize tool alone could not grow them: T1-T3
  ([troubleshooting](troubleshooting.md#turing-geforce-bar1-resize-logs-resize-failed-no-space-left-on-device)).
  What else was tried: [results](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset.md).
- CUDA refused the two different chips although the driver offered P2P, until the shim of T5
  ([troubleshooting](troubleshooting.md#turing-nvidia-smi-topo--p2p-r-shows-ok-but-cuda-has-no-peer-access)).
- On the way back to driver 580, `p2p-fallback.sh` refused until the `RMForceStaticBar1=0` option was back
  ([Undo](#undo)).

**Not tested:** a second Turing pair, another board or another driver version on my side.

## Steps moved to the procedure

Sections that were on this page, for older links:

| Step | Now in |
|---|---|
| <a id="t2-add-the-usb-c-pre-step"></a>T2. Add the USB-C pre-step | [procedure.md](procedure.md#t2-add-the-usb-c-pre-step) |
| <a id="t5-cuda-and-the-integrity-test"></a>T5. CUDA, and the integrity test | [procedure.md](procedure.md#t5-cuda-and-the-integrity-test) |
| <a id="t6-switch-p2p-on-for-every-boot"></a>T6. Switch P2P on for every boot | [procedure.md](procedure.md#t6-switch-p2p-on-for-every-boot) |
| <a id="using-it"></a>Using it | [procedure.md](procedure.md#using-it) |

## Moved from this page

Sections that were on this page, for older links:

| Section | Now in |
|---|---|
| <a id="results"></a>Results | [results/setups.md](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset.md) |
| <a id="what-did-not-work-and-why"></a>What did not work, and why | [results/setups.md](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset.md) |
| <a id="outside-report-four-rtx-2080-ti-on-an-x79-board"></a>Outside report: four RTX 2080 Ti on an X79 board | [results/outside-reports.md](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md) |
| <a id="outside-report-five-rtx-2080-ti-22-gb-on-a-four-socket-server"></a>Outside report: five RTX 2080 Ti 22 GB on a four-socket server | [results/outside-reports.md](../reports/4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md) |
