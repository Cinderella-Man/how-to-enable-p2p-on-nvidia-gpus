# Boards and slots: will P2P work on yours?

- **What you get:** whether the data between your cards gets through on your motherboard, and how fast, before you
  install anything: the short rules, a check for your own board, and every board tested so far.
- **Who it is for:** anyone with two or more NVIDIA cards who wants them to exchange data directly, with this guide's
  P2P or with VRAMShare. Which driver your cards need is a separate question, answered in the
  [README](../README.md#which-path-is-yours).
- **How to use it:** read [In short](#in-short), find out which slot each card sits in
  ([Check your board](#check-your-board)), then search [the table](#what-is-known-board-by-board) for your board's
  name.

The **motherboard** decides whether the traffic between the two cards gets through, and how fast. With
[P2P](glossary.md#p2p-peer-to-peer-peer-access) one card reads or writes the other card's memory directly. That data
travels from one card through the board's PCIe paths into the other card, and each board has its own paths. This page
collects what is known, per board, from the test rig, three other machines, upstream's machine and the outside
reports in the table below. Upstream is the project the patched driver comes from.

## In short

The rules go by where the two cards sit. A **CPU slot** is wired straight to the CPU: the card is on CPU lanes. A
**chipset slot** is wired to the motherboard's chipset, a second chip that shares one narrow link to the CPU among
several devices. On a consumer board the first long slot is usually a CPU slot and the lower ones chipset slots
([glossary](glossary.md#cpu-slot-cpu-lanes-chipset-slot)). Speeds are in GB/s: how much data crosses from one card to
the other per second.

- **Best: both cards on CPU lanes** (not on an Intel desktop CPU, which has its own entry below). The CPU splits its [lanes](glossary.md#pcie-slot-lanes-x4-x8-x16) x8/x8 or
  x16/x16 between the two slots, with no switch in between. Upstream's machine got 10.27 GB/s one way and 19.33 GB/s
  both ways at once. Two RTX 3090s on another X99 board got the same
  ([outside report](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md)).
- **Works with limits: one card in a chipset slot.** The chipset's link caps the speed: about 3 GB/s each way on the
  test rig's B550. On AMD's AM5 chipset (B650, X670, X870), copies into the chipset card ran at 2.2-2.5 GB/s
  in three outside reports. Copies the other way were more than twice as fast. Two used CUDA P2P on X870 boards
  ([two RTX 30 cards](../reports/ryzen7-9800x3d_msi-pro-x870-p-wifi_rtx3090ti_rtx3090-chipset.md)
  and [two RTX 50 cards](../reports/ryzen7-9800x3d_msi-mag-x870-tomahawk-wifi_rtx5080_rtx5060ti-8gb-chipset.md)). The third used
  [VRAMShare](https://github.com/Cinderella-Man/vramshare/blob/main/reports/ryzen5-7600_msi-b650-gaming-plus-wifi_rtx4090_rtx3060-chipset.md)
  on a B650, where the route through system RAM was faster. Some traffic patterns break, and how depends on the chipset. On the B550, heavy reads in both
  directions at once reset the machine. On an Intel B460 (outside report), reads do not work at all.
- **Did not work on two of three boards: two cards behind the same chipset.** On an Intel Z390 and an AMD B550 every
  byte between them was lost, with no error,
  while `nvidia-smi topo -p2p r` says `OK`. `OK` means only that the driver
  [offers](glossary.md#offered-and-verified) P2P for the pair. Each of the two works with a card on CPU lanes. Seen
  twice on 2026-11-27. Once on an Intel Z390 with three RTX A2000s, with CUDA P2P on NVIDIA's
  [stock driver](glossary.md#stock-driver-patched-driver): an outside report
  ([issue #5](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/5)). Once on the test rig's
  AMD B550 with VRAMShare's [memory sharing](glossary.md#memory-sharing-vramshare), where the chipset's own ports
  answer the traffic with "Unsupported Request"
  ([VRAMShare's troubleshooting](https://github.com/Cinderella-Man/vramshare/blob/main/docs/troubleshooting.md#two-cards-behind-one-amd-chipset-the-copy-finishes-nothing-arrives)).
  Keep at most one card that uses P2P behind the chipset. The exception so far is an AMD X570, in an outside report:
  two RTX 3060s behind its chipset passed the integrity test both ways, at 6.45 GB/s
  ([the report](../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md)). On another board, run the integrity test on that pair.
- **More cards than CPU slots: a splitter in the CPU slot.** Cards beyond the one behind the chipset need CPU lanes,
  for example through a [bifurcation splitter](glossary.md#riser-oculink-bifurcation-splitter) in the CPU slot: the
  BIOS divides one x16 slot into several narrower ones. On the test rig a x16 -> 4 x x4 Gen 3 splitter fixed it: the
  same three cards each on their own CPU port, every pair 3.30 GB/s, 0 wrong. A fourth card in the chipset slot then
  worked with all three, as the one card behind the chipset. First set the board's lane setting for that slot
  (x4x4x4x4) and its speed (Gen3 for a Gen 3 splitter), with one card straight in the slot. With the defaults the B550
  found no card behind the splitter: no picture, its VGA debug light on.
- **Works: cards behind a real PCIe switch.** Four RTX 3090s on a Broadcom PEX88096 switch card (outside report) copied
  26.4 GB/s each way between the pairs measured, on a board whose own slot is PCIe 3.0: the switch carries the copies
  itself, without the CPU. Its windows took extra steps for geforce-bar1-resize
  ([the report](../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md)).
- **Does not work: cards behind the cheap PCIe switches of mining boards.** The switch sends the traffic up to the
  chipset instead of across to the other card, and the chipset drops it. That holds for CUDA P2P and for
  [VRAMShare](https://github.com/Cinderella-Man/vramshare/blob/main/docs/volta-dmabuf.md)'s memory sharing alike.
- **Old Xeon boards (X79 with a Xeon E5 v1/v2): may need one boot option.** The CPU passes 64-bit PCI addresses on
  only in a part of the range the firmware gives Linux. A card's [memory window](glossary.md#bar1-the-memory-window)
  that was enlarged at boot (Turing cards: RTX 20, GTX 16) can land outside that part, and every card then fails to
  start. The one such board reported worked after a boot option
  ([troubleshooting](troubleshooting.md#after-the-bar1-resize-every-card-fails-kbusverifybar2_gm107--returned-garbage)).
- **Servers with two or more CPU sockets: keep the cards that exchange data on one socket.** Between two sockets the
  traffic crosses the link between the CPUs. On a four-socket Xeon E7 v4 (outside report) writes into the other card
  ran at 0.23 GB/s, about 25 times slower than copies through [system RAM](glossary.md#system-ram). On Intel's Xeon
  E5/E7 up to v4 the driver refuses such pairs (`TNS`, [topology not supported](glossary.md#ok-gns-cns-tns-ns)), as
  NVIDIA's own does
  ([troubleshooting](troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory)).
  The patched driver's refusal has not run on a machine with two sockets yet.
- **Intel desktop and laptop CPUs (Core): writes only between CPU root ports, so the driver refuses the pair.** A
  [root port](glossary.md#root-port-host-bridge-socket) is where a slot enters the CPU. NVIDIA states that Intel
  client CPUs support only P2P writes
  ([NVIDIA/open-gpu-kernel-modules#1253](https://github.com/NVIDIA/open-gpu-kernel-modules/issues/1253)). On a Z590
  with a Core i7-11700K (outside report) kernel reads of the other card came back wrong while copies were byte-exact.
  A kernel here is a program running on the GPU, not the Linux kernel. CUDA's peer access needs reads, so such a pair
  should not get P2P. The pinned driver refuses it (`TNS`) since fork commit `e067c4a`
  ([procedure step 9](procedure.md#9-what-the-fork-changes-compared-to-upstream-nothing-to-do)), unless both cards sit
  below one PCIe switch. On the first Intel desktop board reported, a Core i9-10900KF with an RTX 3060 and an RTX 3090
  in its two CPU slots, the refusal ran as designed: `TNS` both ways, no errors
  ([issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10)). No driver can change
  this: it is how the CPU is built. `which-setup.py` knows the rule and names what is left on such a board:
  [VRAMShare](https://github.com/Cinderella-Man/vramshare)'s NCCL fork, which sends NCCL's data from card to card
  without CUDA P2P, or a PCIe switch with both cards below it. On that Core i9-10900KF VRAMShare's writes crossed at
  6.6 GB/s, every word right, while every read came back as `0xffffffff`; its NCCL fork, which writes only on such a
  CPU, made llama.cpp's prompts 11-13 % faster and NCCL 1.5 times as fast as through system RAM. Why, what you would
  see, and what works instead: [intel.md](intel.md).
- **On every board: the IOMMU in passthrough mode** ([procedure step 4](procedure.md#4-iommu-in-passthrough-mode)),
  or writes into the other card can be lost without any error. The
  [IOMMU](glossary.md#iommu-passthrough-iommupt) is the part of the CPU that checks which device may touch which
  memory. And test before you trust it ([below](#check-your-board)).

## Check your board

Before you install anything, with the driver you have now:

1. **Find where each card sits: a CPU slot or a chipset slot.** The board manual's block diagram tells you. So does
   the PCI tree, `lspci -tv`: a card behind the chipset sits under the chipset's own bridges. On the test rig GPU0
   hangs below a CPU root port and two bridges of the B550 chipset, GPU1 straight below a CPU root port.
   `tools/which-setup.py` prints where every card sits and changes nothing
   ([README](../README.md#which-path-is-yours)).
2. **Look at the route and the links.** `nvidia-smi topo -m` shows the path between the cards
   ([how to read it](#the-route)). A slot that is x16 in size may be wired x4 or x1:
   [how to read the real link](troubleshooting.md#p2p-works-but-the-bandwidth-is-low-3-gbs).
3. **Search [the table](#what-is-known-board-by-board) for your board**, or for one with the same chipset and the
   cards in the same kind of slots.

Once P2P is set up, check that the data arrives:

1. **IOMMU in passthrough mode**, [procedure step 4](procedure.md#4-iommu-in-passthrough-mode). Without it the V100
   machine (AMD) and the P40 machine (Intel, outside report) lost data silently.
2. **`nvidia-smi topo -p2p r` must show `OK`.** `OK` is not proof: between two cards behind one chipset it showed `OK`
   and every write was lost, and so did a 16 GB RTX 50 card without
   [static BAR1](glossary.md#static-and-dynamic-bar1), a driver setting. Every case so far:
   [`OK` is not proof](compatibility.md#ok-is-not-proof). So run the next step on every pair.
3. **The [integrity test](glossary.md#integrity-test)**, [procedure step 14](procedure.md#14-integrity-test):
   `ALL PASS` or nothing. It checks writes and reads byte by byte, so it catches lost writes and reads that do not
   work, as on the B460.
4. **The traffic patterns**, [`tools/p2p_patterns.cu`](../tools/p2p_patterns.cu): `r01` and `r10` (reads in each
   direction), `cewbi` and `cerbi` (copies both ways). Each ends with `DATA OK` or `DATA WRONG`. The mode `rbi` (heavy
   reads both ways at once) reset the test rig: run it only with your work saved
   ([troubleshooting](troubleshooting.md#the-machine-resets-data-fabric-sync-flood)).

Tested another board? A report helps: the board, the slots, the cards, and what the integrity test and the traffic
patterns printed (steps 3 and 4), in an
[issue](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues).

## What is known, board by board

One row per board: search the page for your board's name or its chipset (B550, X570, Z390, X99). The outcome comes
first, then the slots, the cards and what was measured. An *outside report* is a reader's own measurement, not
verified here. Two speeds with a slash are the two directions. `PHB`, `SYS` and `NV2` are what `nvidia-smi topo -m`
prints for a path: [the route](#the-route).

| Board, CPU | Outcome | Slots | Cards | What was measured |
|---|---|---|---|---|
| X99, Xeon E5-2696 v4 (upstream's machine) | **works** | each card on its own CPU root port, no switch | 2x RTX 3080 20GB (patched driver) | 10.27 GB/s one way, 19.33 GB/s both ways ([upstream README](https://github.com/Cinderella-Man/geforce-dynbar1-p2p#tested-on)) |
| B550, Ryzen 9 3900X (the test rig) | **works**, **but** heavy reads both ways at once reset the machine | GPU0 in a **chipset slot** (PCIe 3.0 x4), GPU1 in the CPU slot (PCIe 4.0 x16) | With the patched driver: 2x RTX 3090, RTX 3080 12 GB + 10 GB, RTX 2060 + GTX 1650 SUPER. With the stock driver: 2x P106-090. With VRAMShare's memory sharing ([its results](https://github.com/Cinderella-Man/vramshare/blob/main/docs/volta-dmabuf.md)): Tesla V100 + RTX 3090, V100 + RTX 2060 and V100 + GTX 1070 Ti; RTX 2060 + RTX 3060, the same on drivers 595 and 615 ([on 615](https://github.com/Cinderella-Man/vramshare/blob/main/docs/dmabuf-615.md), [driver by driver](https://github.com/Cinderella-Man/vramshare/blob/main/docs/dmabuf-drivers.md)) | Integrity test passed with every pair: about 3 GB/s each way, 5.5 GB/s both ways ([benchmarks](benchmarks.md)). The P106-090s: 0.84 GB/s, their own PCIe 1.0 x4 limit. **But:** both GPUs' kernels reading each other's memory at once, with many threads, reset the machine ([troubleshooting](troubleshooting.md#the-machine-resets-data-fabric-sync-flood)). That was tested only with the Turing pair. Two cards' [copy engines](glossary.md#copy-engine) reading each other through memory sharing did the same once (RTX 3090 + RTX 2060). Memory sharing: V100 + RTX 3090 2.96 / 3.26 GB/s, V100 + RTX 2060 2.91 / 3.28 GB/s, V100 + GTX 1070 Ti 2.96 / 3.28 GB/s, RTX 2060 + RTX 3060 on driver 615 2.93 / 3.28 GB/s (on 595: 2.97 / 3.28), 5.62-5.63 GB/s both ways for all four, byte-exact |
| ASUS TUF GAMING B450-PLUS II, Ryzen 7 5700X | **works with `iommu=pt`** | GPU0 in a **chipset slot** (PCIe 2.0 x4), GPU1 in the CPU slot (PCIe 3.0 x16) | 2x Tesla V100 PCIe 32 GB (stock driver) | 1.62 / 1.67 GB/s, 2.90 GB/s both ways. Without `iommu=pt`, one direction's data was silently lost ([pascal-and-volta](../reports/ryzen7-5700x_asus-tuf-gaming-b450-plus-ii_tesla-v100-32gb_tesla-v100-32gb-chipset.md)). VRAMShare's memory sharing ([its results](https://github.com/Cinderella-Man/vramshare/blob/main/docs/volta-dmabuf.md)): 1.67 / 1.63 GB/s, byte-exact |
| Gigabyte X570 AORUS ULTRA, Ryzen 9 5900X | **works** | GPU0 in a **chipset slot** (PCIe 4.0 x4), GPU1 and GPU2 on CPU lanes (PCIe 4.0 x8 each) | 3x RTX 3090 (patched driver, first as a [trial load](glossary.md#trial-load-boot-install), then at every boot; [three-cards](three-cards.md)) | Integrity test passed on all three pairs. 6.60 GB/s one way and 12.75 GB/s both ways for the two pairs with the chipset card. 13.12 / 13.17 GB/s one way and 16.65 GB/s both ways for the two CPU-lane cards. Two of the cards' vBIOS have no [Resizable BAR](glossary.md#resizable-bar-above-4g-decoding): [geforce-bar1-resize](glossary.md#geforce-bar1-resize) enlarged all three, behind the chipset too |
| Mining board, Celeron 3865U (Intel Sunrise Point-LP chipset) | **does not work** | two ASMedia ASM1184e **switches**, four GPUs each, PCIe 1.0 x1 | 9x P106-090 (stock driver, [`ForceP2P`](glossary.md#forcep2p)) | The driver said yes, the first copy lost all its data ([pascal-and-volta](../reports/celeron-3865u_sunrise-point-lp_8x-p106-090-asm1184e_p106-090-chipset.md)). VRAMShare's memory sharing ([its results](https://github.com/Cinderella-Man/vramshare/blob/main/docs/volta-dmabuf.md#on-a-board-that-does-not-carry-peer-traffic)): the import works, but 0 of 16,777,216 words arrived on every path, without any error |
| ASUS B460, Core i5-10400. Outside report, not verified here | **writes only** | GPU0 on CPU lanes (PCIe 3.0 x8), GPU1 in a **chipset slot** (x4 over DMI 3.0) | 2x RTX 4060 Ti 16GB (driver 620.70.06, a different P2P method) | Writes byte-exact both ways, 5.44 GB/s both ways at once. Every read came back as `0xffffffff`, without any error ([troubleshooting](troubleshooting.md#peer-reads-return-0xffffffff-writes-work)) |
| Z390, Core i3-9100F. Outside report, not verified here ([issue #5](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/5), [write-up and checker](https://gist.github.com/Cavemanmining/f8b12d6ab30dfa992309bfed3b661db2)) | **works between the CPU-port card and either chipset card**; **between the two chipset cards every write is lost** | GPU A on the CPU's x16 root port; GPU B on an x1 riser and GPU C in an x4 slot, **both on the chipset's root ports**; IOMMU off | 3x RTX A2000 12GB (stock driver 580: P2P enabled for these cards) | CPU-port card with either chipset card: 103 GiB checked, byte-exact. Between the two chipset cards every write is lost, copy engine and SM stores, every size, both directions, while `topo -p2p r` says `OK`. No [Xid](glossary.md#xid), the driver's error line, and nothing latched even in the raw error registers of the chipset's ports and the cards (the firmware keeps [AER](glossary.md#aer), the PCIe error reports, from Linux). llama.cpp with `GGML_CUDA_P2P=1` across them printed `0000...` |
| Dual-socket Intel X99. Outside report, not verified here | **works between two cards on the same socket, with `iommu=pt`** | each card on PCIe 3.0 x16 CPU lanes, two cards per socket | 4x Tesla P40 24 GB (stock driver 580) | 10.3 GB/s one way, 19.2 GB/s both ways, byte-exact (the reporter's own test, one pair). Without `iommu=pt` every copy came back wrong, with `DMAR` faults and no error. Across the sockets the driver offers no P2P (`TNS`) ([the report](../reports/2x-xeon_x99_4x-tesla-p40.md)) |
| Huananzhi X99-F8, Xeon E5-2690 v4. Outside report, not verified here ([the report](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md)) | **works** | each card on its own CPU root port, PCIe 3.0 x16, no switch; legacy boot, **no Resizable BAR setting in the BIOS** | 2x RTX 3090 (patched driver), BAR1 enlarged from 256 MB to 32 GB by geforce-bar1-resize | Integrity test passed (264 cases), 10.27 GB/s each way, 19.64 GB/s both ways at once |
| HUANZHI X99-F8 GAMING, Xeon E5-2695 v4. Outside report, not verified here ([the report](../reports/xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064.md)) | **works with limits** | six cards behind a Broadcom PEX88064 **switch** card (x8 to each card) in the CPU's x16 slot, PCIe 3.0; three NVLink bridges; IOMMU off, `disable_acs_redir=on` | 6x RTX 2080 Ti 22 GB (patched driver 620.73.04) | P2P offered on all 15 pairs, data not checked; llama.cpp over six a third faster than through system RAM at `-ub 768`; at `-ub 1024` a card locks ([troubleshooting](troubleshooting.md#a-card-locks-under-long-p2p-transfers-tlb-invalidation-failed-then-gpu-is-probably-locked)) |
| Huananzhi X99-QD3, Xeon E5-2696 v4. Outside report, not verified here ([the report](../reports/xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink.md)) | **works** | RTX 3090 on a CPU root port, PCIe 3.0 x16; RTX 3080 Ti on a CPU root port through an **OCuLink** cable, PCIe 3.0 x4 | RTX 3080 Ti + RTX 3090 (patched driver) | Integrity test passed (264 cases), 3.29 / 2.84 GB/s one way, 3.46 GB/s both ways at once (the x4 link). NCCL with P2P was slower than through system RAM for large messages |
| HP ProLiant DL580 Gen9, 4x Xeon E7-8890 v4 (four sockets). Outside report, not verified here | **works, but slower than system RAM between sockets** | each card on its own CPU root port, PCIe 3.0 x16; three cards on three sockets, two on the fourth, those two joined by an NVLink bridge (`nvidia-smi topo -m`: `SYS` between every other pair, `NV2` for the bridged one) | 5x RTX 2080 Ti 22 GB (patched driver up to `b70b69c`, [the report](../reports/4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md)) | Byte-exact over NVLink (about 38 GB/s) and between two sockets (246 of 252 cases, both ways). But between sockets writes into the other card ran at 0.23 GB/s and reads at 1.3 GB/s, while copies from system RAM to a card peak at a little over 12 GB/s, so a copy staged through system RAM is about 25 times faster (the reporter's estimate). The pinned driver refuses such pairs, as NVIDIA's own does; that refusal has not run on such a machine yet ([troubleshooting](troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory)). The reporter's table after the fix shows `TNS` for them, but whether the pinned build was loaded for it is not reported. No pair of PCIe cards on one socket to compare: the only two on one socket are the NVLink pair |
| Intel X79, Xeon E5-2680 v2 (one socket). Outside report, not verified here | **works, after a boot option for the board's 64-bit window** | four cards, every pair through the CPU (`PHB`); slots and links not reported | 4x RTX 2080 Ti 11 GB (patched driver, [the report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md)) | The grown windows first landed where the CPU does not decode them, and every card failed to start until `memmap=` kept Linux out of that range ([troubleshooting](troubleshooting.md#after-the-bar1-resize-every-card-fails-kbusverifybar2_gm107--returned-garbage)). Then the integrity test passed on all six pairs: 3.1-5.2 GB/s one way, 10.4 GB/s both ways, 0.9 µs. Room for four 16 GiB windows, not more |
| ASUS ROG STRIX Z590-A, Core i7-11700K. Outside report, not verified here ([geforce-dynbar1-p2p#9](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/9)) | **writes only** | each card on its own CPU root port, no switch | 2x RTX 3090 (patched driver) | Copies and kernel writes byte-exact, but kernel reads of the other card returned wrong data, while `topo -p2p r` said `OK` and CUDA offered peer access. NVIDIA states that Intel client CPUs support only P2P writes ([NVIDIA/open-gpu-kernel-modules#1253](https://github.com/NVIDIA/open-gpu-kernel-modules/issues/1253)) |
| MSI PRO X870-P WIFI, Ryzen 7 9800X3D. Outside report, not verified here ([geforce-dynbar1-p2p#10](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/10)) | **works, slow in one direction** | GPU0 in the CPU slot (PCIe 4.0 x16), GPU1 in a **chipset slot** (PCIe 4.0 x4) | RTX 3090 Ti + RTX 3090 (patched driver) | Integrity test passed (264 cases). But from the CPU-slot card into the chipset card 2.24 GB/s against 6.42 GB/s the other way, slower than copies through system RAM on the stock driver (4.65 GB/s). On such a board compare P2P with copies through system RAM in both directions |
| ASUS TUF GAMING X570-PRO, Ryzen 7 5800X. Outside report, not verified here ([#6](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/6)) | **works, with `iommu=pt`** | GPU0 in a **chipset slot** (PCIe 4.0 x4), GPU1 in the CPU slot (PCIe 3.0 x16, the card's own limit) | RTX 3060 12 GB + RTX 2070 8 GB (patched driver and a [patched copy of `libcuda`](glossary.md#the-shim-the-patched-copy-of-libcuda): two generations, [the report](../reports/ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md)) | 6.59 GB/s each way, the chipset link's limit (the X570 AORUS ULTRA's chipset slot above: 6.60 GB/s), byte-exact by the reporter's own SHA-256 checks. With Ubuntu's default IOMMU mode the kernel logged `IO_PAGE_FAULT` under load from both cards, and NVMe drives dropped off during heavy writes |
| Supermicro H12SSL-i, AMD EPYC 7302, one socket. Outside report, not verified here ([geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1)) | **works** | each card on its own CPU root port, PCIe 4.0 x16, over two of the CPU's root complexes, no switch; `iommu=pt` | 3x RTX 3090 24 GB (patched driver, trial load) | llama.cpp built with NCCL (`-sm tensor`, Qwen3.8-27B Q4_K_M): prompts 3.2x and generation +7 % with `NCCL_P2P_LEVEL=PHB` or `SYS`, no gain without it; with `NCCL_P2P_READ_ENABLE=1` prompts 45 % slower ([the report](../reports/epyc-7302_supermicro-h12ssl-i_3x-rtx3090.md)). Integrity test passed on all three pairs (4.1 TiB byte-exact), 26.4 GB/s one way and 51.2 GB/s both ways on every pair |
| ASRock X470 Taichi Ultimate, Ryzen 9 3950X. Outside report, not verified here ([the report](../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md)) | **works** | four cards on a Broadcom PEX88096 **switch** card (PCIe 4.0 x16 to each card) in the CPU slot, PCIe 3.0 x16 to the CPU; no IOMMU on this board | 4x RTX 3090 (patched driver) | 26.36 GB/s each way and 52.20 both ways on every pair measured; integrity test passed on three of the six pairs; vLLM tensor parallel over four cards 4.5x faster for one user (the switch also replaced two x1 links) |
| ASUS Pro WS TRX50-SAGE WIFI, AMD Threadripper 9960X. Outside report, not verified here ([the report](../reports/threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md)) | **works** | each card on its own CPU root port (`NODE`), PCIe 5.0 x16 and x8, no switch; `iommu=pt` | 2x RTX 5090 32 GB (NVIDIA's own driver 615.71.09, no patch) | `p2p_patterns` `DATA OK` in every test, 25-28 GB/s each way, both cards reading each other at once included; vLLM tensor parallel 21-24 % more tokens/s for many users at once |
| ASUS PRIME B650-PLUS, Ryzen 5 9600. Outside report, not verified here ([the report](../reports/ryzen5-9600_asus-prime-b650-plus_3x-rtx3060-ga106-pex8749_rtx3060-ga104-pex8749.md)) | **works** | four cards behind a PEX8749 PCIe 3.0 **switch** card (x8 to each card) in the CPU's x16 slot; `iommu=pt` | 4x RTX 3060 12 GB, three GA106 + one GA104 (patched driver 615.71.09, opt-in) | integrity test passed on the three GA106 pairs, 6.59 GB/s each way and 12.4 both ways; the GA104 pairs got no CUDA peer access (two different chips; the shim not tried) |
| MSI B550-A PRO, Ryzen 5 3600. Outside report, not verified here ([the report](../reports/ryzen5-3600_msi-b550-a-pro_rtx3060-ga104_rtx3060-ga104-chipset.md)) | **works** | card A in a **chipset slot** (PCIe 3.0 x4), card B in the CPU slot (PCIe 4.0 x16); `iommu=pt` | 2x RTX 3060 12 GB, GA104 (patched driver 620.73.04, opt-in) | integrity test passed; 3.28 / 2.70 GB/s one way, 5.21 both ways; HyperQwen tensor parallel +20 % with 96 clients |
| Gigabyte X570 UD, Ryzen 5 3600. Outside report, not verified here ([the report](../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md)) | **works, two cards behind the chipset included** | GPU 0 and GPU 1 in **chipset slots** (PCIe 4.0 x4 each), GPU 2 in the CPU slot (PCIe 4.0 x16); `iommu=pt` | 3x RTX 3060 12 GB, one GA106 + two GA104 (patched driver 620.73.04, opt-in, the chip shim) | integrity test passed on all three pairs; 6.45 GB/s one way between the two chipset cards and 6.45 in all both ways, 6.59 / 12.73 with the CPU-slot card; NCCL all-reduce 22 % faster at 16 MiB with the shim and `NCCL_P2P_LEVEL=PHB`; two GA104s in the same chipset slots passed too, without the shim |
| Huananzhi X79 ZHIZUN, Xeon E5-1680 v2. [Outside report](../reports/xeon-e5-1680v2_huananzhi-x79-zhizun_2x-rtx3060-ga106.md) | **works** | both on CPU lanes, PCIe 3.0 x16 | 2x RTX 3060 12 GB (GA106) | 10.29 / 10.28 GB/s, NCCL 21 % faster at 1 GiB than on the stock driver |
| MSI MAG X870 TOMAHAWK WIFI, Ryzen 7 9800X3D. [Outside report](../reports/ryzen7-9800x3d_msi-mag-x870-tomahawk-wifi_rtx5080_rtx5060ti-8gb-chipset.md) | **works with limits** | RTX 5080 on CPU lanes, RTX 5060 Ti behind the chipset at PCIe 4.0 x4 | RTX 5080 + RTX 5060 Ti 8 GB | with the chip shim, 2.46 GB/s into the chipset card and 6.17 GB/s out. With P2P on, Basalt read about 70 % fewer tokens/s at 32K and 64K than with it off |
| ASUS ROG STRIX X570-F GAMING, Ryzen 9 5950X. [Outside report](../reports/ryzen9-5950x_asus-rog-strix-x570-f-gaming_2x-rtx3090.md) | **works** | both on CPU lanes, PCIe 4.0 x8 each | 2x RTX 3090 | vLLM generated 12-24 % faster per user with its own all-reduce |
| Huananzhi H12D-8D, EPYC 7452. [Outside report](../reports/epyc-7452_huananzhi-h12d-8d_4x-rtx3080-20gb.md) | **works** | four CPU host bridges, PCIe 4.0 x16 each | 4x RTX 3080 20 GB | all six pairs passed at 26.3 GB/s each way after the engine stopped. With a model loaded the machine reset |

## What the board decides

Why the rules above hold: the route the data takes, the slowest link on it, and which kinds of traffic the board
carries.

### The route

`nvidia-smi topo -m` shows the path between the two cards:

```bash
nvidia-smi topo -m
```

| Shown | Path between the two GPUs |
|---|---|
| `PIX`, `PXB` | through one or more PCIe switches, without the CPU (on mining boards: the switches that fail above) |
| `PHB` | through the CPU's PCIe host bridge: two CPU slots, or one CPU slot and one chipset slot (the test rig shows `PHB`) |
| `NODE`, `SYS` | between host bridges of one socket (`NODE`) or between CPU sockets (`SYS`). Across sockets P2P can be slower than system RAM, and on Intel's Xeon E5/E7 up to v4 the driver refuses it ([troubleshooting](troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory)) |

`topo -m` does not tell a CPU slot from a chipset slot. The board manual's block diagram does, or the PCI tree: step 1
of [Check your board](#check-your-board). The same letters, in a few words each:
[glossary](glossary.md#phb-sys-node-pix-nv2).

### The speed

The slowest link on the path sets the speed, in both directions. A chipset slot shares the chipset's own link to the
CPU (PCIe 3.0 x4 on the B550, DMI 3.0 on Intel 400-series boards, about 4 GB/s), and a slot that is x16 in size may be
wired x4 or x1. How to read the real link:
[troubleshooting](troubleshooting.md#p2p-works-but-the-bandwidth-is-low-3-gbs).

### What gets through

A **write** into the other card needs no answer, and every board above that carried P2P at all carried writes. A
**read** needs an answer back across the same path, and that is where chipsets differ:

| | Writes | Reads, one direction at a time | Reads, both directions at once, heavy |
|---|---|---|---|
| CPU lanes (upstream X99) | yes | yes | not tested |
| CPU lanes, Intel X99 (two outside reports, RTX 30) | yes | yes (integrity test) | not tested |
| CPU lanes, Intel X79 (outside report) | yes | yes (integrity test, all six pairs) | not tested |
| CPU lanes, AMD X570 (two RTX 3090s at x8, Ryzen 9 5900X) | yes | yes | **yes**: vLLM's own all-reduce ran clean in every run (prompts of 1,024 tokens included; [vLLM page](../benchmarks/vllm/README.md#two-rtx-3090s-on-an-x570-cpu-lanes-vllms-own-all-reduce-works)) |
| CPU lanes, AMD TRX50 (outside report, two RTX 5090s at x16 and x8) | yes | yes (`p2p_patterns`) | **yes**: `rbi` clean up to 680 blocks x 256 threads, the machine did not reset |
| X570 chipset slot (three RTX 3090s) | yes | yes, byte-exact (integrity test) | not tested |
| B550 chipset slot (test rig) | yes | yes, byte-exact | **resets the machine** (CUDA kernels on two different Turing chips; once with Vulkan copy engines on an RTX 3090 + RTX 2060; identical cards not tested) |
| B550 chipset slot (outside report, two RTX 3060s, PCIe 3.0 x4) | yes | yes, byte-exact (integrity test) | not tested |
| B460 chipset slot (outside report) | yes | **no**: `0xffffffff` | no |
| Two CPU root ports of an Intel client CPU, Z590 (outside report) | yes | **no**: wrong data | no |
| X870 chipset slot (outside report) | yes, but slow into the chipset card | yes (integrity test) | not tested |
| Two chipset slots, card to card: B550 (test rig, memory sharing), Z390 (outside report, CUDA P2P) | **no** | no | no |
| Two chipset slots, card to card: X570 (outside report, two RTX 3060s, CUDA P2P) | yes | yes, byte-exact (integrity test) | not tested |
| Behind a PEX8749 PCIe 3.0 switch card on an AM5 board (outside report, three RTX 3060s) | yes | yes, byte-exact (integrity test) | not tested |
| ASM1184e switch (mining board) | **no** | no | no |

What that means for your programs:

- [NCCL](glossary.md#nccl) mostly writes. It is the library that moves data between cards for PyTorch, and for vLLM
  with its custom all-reduce off. On the test rig NCCL ran clean on every pair.
- On an Intel CPU NCCL uses no P2P through the CPU (two CPU slots, or a CPU slot and a chipset slot) unless
  `NCCL_P2P_LEVEL=PHB` is set
  ([troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).
- vLLM's custom all-reduce, on by default whenever CUDA offers P2P, reads in both directions at once
  ([benchmarks/vllm](../benchmarks/vllm/README.md)). That is the pattern that reset the test rig. Between two identical
  RTX 3090s on an X570's CPU lanes it ran clean and was vLLM's fastest setting, so there leave it on; with a card in a
  chipset slot or two different chips, turn it off ([procedure](procedure.md#vllm-and-its-own-all-reduce)).

## Moved from this page

Sections that were on this page, for older links:

| Section | Now in |
|---|---|
| <a id="outside-reports-rtx-30-pairs-on-two-huananzhi-x99-boards"></a>Outside reports: RTX 30 pairs on two Huananzhi X99 boards | [results/outside-reports.md](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md) |
| <a id="outside-report-two-rtx-3090s-on-a-huananzhi-x99-f8"></a>Outside report: two RTX 3090s on a Huananzhi X99-F8 | [results/outside-reports.md](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md) |
| <a id="outside-report-rtx-3080-ti--rtx-3090-on-a-huananzhi-x99-qd3"></a>Outside report: RTX 3080 Ti + RTX 3090 on a Huananzhi X99-QD3 | [results/outside-reports.md](../reports/xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink.md) |
