<a id="compatibility"></a>
# Will P2P work with your cards?

- **What you get:** for your kind of cards, which driver and which page to follow; and for every machine tried so
  far, mine and readers', whether it worked and how fast.
- **Who it is for:** anyone deciding whether to set P2P up. Find your cards in the first table, then look for a
  machine like yours under [Status](#status).
- **How to use it:** search this page for your card's or your board's name, such as `RTX 3060` or `X99`. At the
  machine, `python3 tools/which-setup.py` answers the same question for the cards and slots you really have.

The lists under [Status](#status) only grow: every new machine, working or not, gets a row here and a file in
[reports/](../reports/README.md), the one place with every machine's story. To add yours, see
[add your report](../reports/README.md#add-your-report).

## Which path, in detail

| Your two cards | Chip | Driver | Follow | Tested here |
|---|---|---|---|---|
| RTX 3080, 3080 Ti, 3090, 3090 Ti | GA102 (Ampere) | the patched open driver, 620.73.04 (615.71.09 before 2026-12-11) | [procedure.md](procedure.md) | **verified**: 2x RTX 3090 and RTX 3080 12 GB + 10 GB (both with driver 615.71.09); 3x RTX 3090 on another machine, at every boot, with 620.73.04 since 2026-12-11 ([three cards](three-cards.md)); outside reports: 2x RTX 3090 and RTX 3080 Ti + RTX 3090 on Intel X99 boards ([the reports](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md)); 4x RTX 3090 behind a PCIe switch on an AMD X470 ([the report](../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md)) |
| RTX 20 series, GTX 16 series | Turing | the patched driver, plus a bigger memory window at every boot and P2P switched on per card | [procedure.md](procedure.md), then [turing.md](turing.md) | **works, experimental**: RTX 2060 + GTX 1650 SUPER (with driver 615.71.09; I have not run it with 620.73.04 yet); outside reports: 4x RTX 2080 Ti on an Intel X79 board, 5x RTX 2080 Ti 22 GB on a four-socket server; with 620.73.04, 6x RTX 2080 Ti 22 GB behind a PCIe switch: P2P on all pairs, a card locks at llama.cpp's `-ub 1024`, data not checked ([the report](../reports/xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064.md)) |
| GTX 10 series, P106 / P104 mining cards | Pascal | NVIDIA's stock driver 580, no patch | [pascal-and-volta.md](pascal-and-volta.md) | **verified**: 2x P106-090 |
| Tesla V100 | Volta | NVIDIA's stock driver 580, no patch | [pascal-and-volta.md](pascal-and-volta.md) | **verified**: 2x V100 PCIe 32 GB, on another machine |
| Two generations: RTX 2060 + RTX 3060 | Turing + Ampere | the patched driver; then a patched copy of `libcuda` (CUDA peer access), or the fork's key for writes through the other card's memory window | [procedure.md](procedure.md) (step 4b for the Turing card's window, with [turing.md](turing.md) T2), then [mixed-generations.md](mixed-generations.md) | **works, experimental**: RTX 2060 + RTX 3060 (with driver 615.71.09; not run with 620.73.04 yet); outside report: RTX 2070 + RTX 3060 (CUDA peer access) |
| RTX 3050 to 3070 Ti, RTX 40 series | other Ampere chips, Ada | the patched driver; P2P opt-in per card upstream | [procedure.md](procedure.md), with its [opt-in for every boot](procedure.md#cards-that-need-the-opt-in) | **an RTX 3060 with an RTX 3090 works** on my test rig with the opt-in and the chip shim, data checked with the integrity test, also at every boot ([report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)); outside reports: **RTX 3060 pairs work** with the opt-in, data checked with the integrity test: three GA106 cards ([report](../reports/ryzen5-9600_asus-prime-b650-plus_3x-rtx3060-ga106-pex8749_rtx3060-ga104-pex8749.md)), two GA104 cards ([report](../reports/ryzen5-3600_msi-b550-a-pro_rtx3060-ga104_rtx3060-ga104-chipset.md)), and a GA106 with two GA104 through the chip shim ([report](../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md)); other models and RTX 40 not tested |
| RTX 50 series | Blackwell | upstream leaves these to NVIDIA's own driver, which offers BAR1 P2P (untested upstream too). **16 GB cards** (BAR1 only as large as their memory) need static BAR1 forced first, or P2P shows `OK` while copies lose their data ([troubleshooting](troubleshooting.md#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data)). Two **32 GB RTX 5090s** needed no reserved-memory setting for it. In the three reports with checked data on NVIDIA's own driver, the BAR1 kind of P2P (`RMPcieP2PType=1`) was set as well, and on driver 620.85.02 the copies were wrong without it. Two **different chips** (an RTX 5070 Ti with an RTX 5060 Ti) also need the chip-ID shim of [procedure step T5](procedure.md#t5-cuda-and-the-integrity-test) | upstream's [README](https://github.com/Cinderella-Man/geforce-dynbar1-p2p) | not tested here; outside reports: **two RTX 5090s work**, data checked with `tools/p2p_patterns`, on NVIDIA's own 615.71.09, no shim; vLLM 21-24 % more tokens per second for many users at once ([the report](../reports/threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md)); **RTX 5070 Ti + RTX 5060 Ti 16 GB works**, data checked with `tools/p2p_patterns`, on NVIDIA's own 620.85.02 with those settings ([the report](../reports/ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md)); [RTX 5080 + RTX 5060 Ti 8 GB](../reports/ryzen7-9800x3d_msi-mag-x870-tomahawk-wifi_rtx5080_rtx5060ti-8gb-chipset.md) works with the chip shim on 620.73.04, slower into the chipset slot. RTX 5080 + RTX 5060 Ti 16 GB, `NS` on NVIDIA's 620.73.04, offered (`OK`) with another P2P patch, data not checked yet ([issue #4](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/4)) |

A card with a card of another generation that has no row here, such as a Tesla V100 beside an RTX 3090: see
[When P2P is not possible](#when-p2p-is-not-possible-what-vramshare-tested).

**Every row is Linux.** The guide patches NVIDIA's Linux driver. On Windows nothing of it can be installed, and Linux
under Windows (WSL2) does not help either: Windows' own driver keeps the cards there, and WSL never loads NVIDIA's Linux
kernel modules. On a Windows PC: Ubuntu 26.04 beside Windows (dual boot).

## `OK` is not proof

`nvidia-smi topo -p2p r` showing `OK` (and `cudaDeviceCanAccessPeer` = 1) means only that the driver offers P2P for
that pair. It does not mean the data arrives, nor that P2P is faster than going through system RAM. So this guide says
**offered** for `OK` and **verified** only once the data was checked, and so does the fork's `p2p-check.sh`: without
`--integrity` a clean run ends in `SETUP OK, DATA NOT CHECKED`, and `ALL PASS` comes only from the integrity test.
So far `OK` was wrong in all of these cases, most of them without any error:

| `OK`, but | When | Seen on |
|---|---|---|
| every write is lost | both cards behind the same chipset (not on an AMD X570: there two passed, in an outside report, [the report](../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md)) | Intel Z390 (outside report), AMD B550 ([troubleshooting](troubleshooting.md#nvidia-smi-topo--p2p-r-says-ok-but-nothing-arrives-between-two-cards)) |
| copies are lost or blocked | the IOMMU translating addresses instead of passthrough | two Tesla V100s on an AMD B450, four Tesla P40s on an Intel X99 (outside report) ([troubleshooting](troubleshooting.md#peer-copies-faster-than-the-link-allows-or-io_page_fault-from-nvidia)) |
| every copy is lost, at a speed no link can carry | a 16 GB RTX 50 card without static BAR1, or (on driver 620.85.02) without the BAR1 kind of P2P, `RMPcieP2PType=1` | RTX 5060 Ti 16 GB (outside report); RTX 5070 Ti + RTX 5060 Ti 16 GB (outside report) ([troubleshooting](troubleshooting.md#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data)) |
| every read returns `0xffffffff`, writes work | one card behind an Intel B460 chipset | 2x RTX 4060 Ti (outside report) ([troubleshooting](troubleshooting.md#peer-reads-return-0xffffffff-writes-work)) |
| kernel reads of the other card return wrong data; copies and writes are byte-exact | two CPU root ports of an Intel client CPU (Core i7-11700K on a Z590), with the driver forcing reads on | 2x RTX 3090 (outside report, [geforce-dynbar1-p2p#9](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/9)); NVIDIA: Intel client CPUs support only P2P writes ([#1253](https://github.com/NVIDIA/open-gpu-kernel-modules/issues/1253)); the pinned driver refuses such pairs since fork commit `e067c4a`; the refusal ran as designed on a Core i9-10900KF with an RTX 3060 + RTX 3090 (`TNS`, [issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10)) |
| the first copy loses all its data | cards behind a mining board's PCIe switches, P2P forced on | 9x P106-090 ([pascal-and-volta](../reports/celeron-3865u_sunrise-point-lp_8x-p106-090-asm1184e_p106-090-chipset.md)) |
| byte-exact, but about 25 times slower than through system RAM | cards on two CPU sockets of a Xeon E7 v4 server | 5x RTX 2080 Ti (outside report) ([troubleshooting](troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory)) |
| CUDA gives no peer access at all | two different Turing chips; two different Ampere chips; two different Blackwell chips; two GPU generations | RTX 2060 + GTX 1650 SUPER, an RTX 3060 GA106 + an RTX 3060 GA104 (outside reports), an RTX 3060 + RTX 3090 ([setups](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)), RTX 5070 Ti + RTX 5060 Ti (outside report), RTX 2060 + RTX 3060 ([turing.md T5](procedure.md#t5-cuda-and-the-integrity-test), [mixed-generations](mixed-generations.md#why-cuda-says-no)) |

What does prove it:

- **The data, checked.** The integrity test ([procedure step 14](procedure.md#14-integrity-test): `ALL PASS`)
  compares every byte, both directions, many sizes. With another driver or patch,
  [`tools/p2p_patterns.cu`](../tools/p2p_patterns.cu) needs only `nvcc`: `r01` and `r10` (reads), `cewbi` and `cerbi`
  (copies both ways), each ending with `DATA OK` or `DATA WRONG`. The two copy modes send the same data for the whole
  run and compare once at the end: they catch copies that never arrive, not one that is lost in between.
  `which-setup.py --test` checks copies only, not reads.
- **A speed the link can carry.** A copy faster than the slower card's PCIe link allows means the data is not arriving
  (6.6 GB/s into a 2 GB/s link on the V100s, 69-72 GB/s on the RTX 5060 Ti, 51-72 GB/s on an RTX 5070 Ti + RTX 5060 Ti
  at PCIe 5.0 x8).
- **For NCCL, PyTorch and vLLM, the `via` line.** NCCL has its own rule and can still go through system RAM
  ([troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).

## Status

Every setup tried so far. Each row links to the full report or to its section [below](#each-setup-in-detail).

<a id="cards-on-our-machines"></a>
### Cards on my machines

| Cards | Result |
|---|---|
| [Two RTX 3090s](#the-procedure-itself) | **verified** |
| [RTX 3080 12 GB + RTX 3080 10 GB](#the-procedure-itself) | **verified** |
| [RTX 2060 + GTX 1650 SUPER](#rtx-2060--gtx-1650-super-two-turing-chips) (two Turing chips) | **works, experimental**; vLLM about the same speed; one pattern [resets the machine](#both-cards-reading-each-others-memory-at-once-the-machine-resets) |
| [Three RTX 3090s, one behind the chipset](#three-rtx-3090s-on-an-x570-one-behind-the-chipset) | **verified** |
| [RTX 2060 + RTX 3060](#rtx-2060--rtx-3060-two-generations) (two generations) | **works, experimental** |
| [RTX 3060 + RTX 3090](#rtx-3060--rtx-3090-two-different-rtx-30-chips) (two different RTX 30 chips, the RTX 3090 behind the chipset) | **verified** with the RTX 3060's opt-in and the chip shim, also at every boot; vLLM's own all-reduce runs but is slower: leave it off |
| [Two Tesla V100s](#two-tesla-v100s-on-nvidias-stock-driver-580) | **verified** with the IOMMU in passthrough mode |
| [Two P106-090s](#two-p106-090s-on-nvidias-stock-driver-580) | **verified**; on a mining board it does not |

### Readers' machines (outside reports)

| Cards | Board | Result |
|---|---|---|
| [Two RTX 3090s](#two-rtx-3090s-on-a-huananzhi-x99-f8) | Huananzhi X99-F8, no Resizable BAR in the BIOS | **works** |
| [RTX 3080 Ti + RTX 3090](#rtx-3080-ti--rtx-3090-on-a-huananzhi-x99-qd3) | Huananzhi X99-QD3, one card on an OCuLink cable | **works**, at the x4 link's speed |
| [Three RTX 3090s](#three-rtx-3090s-on-a-supermicro-h12ssl-i-epyc-7302) | Supermicro H12SSL-i, EPYC 7302 | **works**; llama.cpp in tensor split: prompts 3.2x against NCCL through system RAM, generation +69 % against layer split |
| [Four RTX 2080 Ti](#four-rtx-2080-ti-on-an-intel-x79-board) | Intel X79 | **works** |
| [Five RTX 2080 Ti 22 GB](#five-rtx-2080-ti-22-gb-in-a-four-socket-hp-dl580-gen9) | four-socket HP DL580 Gen9 | **works, but slower than system RAM** between sockets |
| [RTX 2070 + RTX 3060](#rtx-2070--rtx-3060-on-an-amd-x570-board) | AMD X570 | **works** |
| [Three RTX A2000 12GB](#three-rtx-a2000-12gb-on-an-intel-z390) | Intel Z390, two cards in chipset slots | **works** with the CPU-slot card; **nothing arrives** between the two chipset cards |
| [RTX 5080 + RTX 5060 Ti 16 GB](#rtx-5080--rtx-5060-ti-16-gb-on-an-asus-x670e) | ASUS X670E | **offered, data not checked yet** |
| [Four RTX 3090s behind a PCIe switch](#four-rtx-3090s-behind-a-pex88096-switch-on-an-asrock-x470) | ASRock X470 Taichi Ultimate, a PEX88096 switch card | **works**; 26.36 GB/s each way |
| [RTX 5070 Ti + RTX 5060 Ti 16 GB](#rtx-5070-ti--rtx-5060-ti-16-gb-on-an-asus-b850) | ASUS ProArt B850-CREATOR | **works** on NVIDIA's own driver, data checked; llama.cpp prompts 7 % faster |
| [RTX 3060 + RTX 3090](#rtx-3060--rtx-3090-on-an-intel-core-i9-10900kf) | Alienware, Intel Core i9-10900KF, both cards in CPU slots | **not possible** on any driver: the CPU passes writes between its slots, not reads; the patched driver refuses the pair (`TNS`), as designed. VRAMShare works there ([intel.md](intel.md)) |
| [Two RTX 5090s](#two-rtx-5090s-on-an-asus-pro-ws-trx50-sage-wifi) | ASUS Pro WS TRX50-SAGE WIFI, Threadripper 9960X | **works** on NVIDIA's own driver, data checked; vLLM 21-24 % more tokens/s for many users at once |
| [Four RTX 3060s behind a PCIe switch](#four-rtx-3060s-behind-a-pex8749-switch-on-an-asus-b650) | ASUS PRIME B650-PLUS, a PEX8749 switch card | **works** on the three GA106 pairs; the GA104 got no CUDA peer access (the shim not tried) |
| [Two RTX 3060s (GA104)](#two-rtx-3060s-ga104-on-an-msi-b550-a-pro) | MSI B550-A PRO, one card in the chipset slot | **works**, at the chipset slot's 3 GB/s |
| [Three RTX 3060s, two different chips](#three-rtx-3060s-two-different-chips-on-a-gigabyte-x570-ud) | Gigabyte X570 UD, two cards behind the chipset | **works** with the chip shim, the two chipset cards included |
| [Three RTX 3060s (GA104), two behind the chipset](#three-rtx-3060s-ga104-two-behind-the-chipset-of-a-gigabyte-x570-ud) | Gigabyte X570 UD, the same machine with one chip | **works** without the shim; llama.cpp prompts 14 % faster than through system RAM, generation 4 %, and 7 % more with the NCCL fork |
| [Six RTX 2080 Ti 22 GB behind a PCIe switch](#six-rtx-2080-ti-22-gb-behind-a-pex88064-switch-on-a-huananzhi-x99-f8) | HUANZHI X99-F8 GAMING, a PEX88064 switch card, driver 620.73.04 | **works with limits**: llama.cpp a third faster than through system RAM at `-ub 768`; at `-ub 1024` a card locks |
| [Two RTX 3060 12 GB (GA106)](../reports/xeon-e5-1680v2_huananzhi-x79-zhizun_2x-rtx3060-ga106.md) | Huananzhi X79 ZHIZUN, both on CPU lanes, PCIe 3.0 x16 | **works**. 10.29 / 10.28 GB/s, NCCL 21 % faster at 1 GiB than on the stock driver |
| [RTX 5080 + RTX 5060 Ti 8 GB](../reports/ryzen7-9800x3d_msi-mag-x870-tomahawk-wifi_rtx5080_rtx5060ti-8gb-chipset.md) | MSI MAG X870 TOMAHAWK WIFI, RTX 5080 on CPU lanes, RTX 5060 Ti behind the chipset at PCIe 4.0 x4 | **works with limits**. With the chip shim, 2.46 GB/s into the chipset card and 6.17 GB/s out. With P2P on, Basalt read about 70 % fewer tokens/s at 32K and 64K than with it off |
| [Two RTX 3090s](../reports/ryzen9-5950x_asus-rog-strix-x570-f-gaming_2x-rtx3090.md) | ASUS ROG STRIX X570-F GAMING, both on CPU lanes, PCIe 4.0 x8 each | **works**. vLLM generated 12-24 % faster per user with its own all-reduce |
| [Four RTX 3080 20 GB](../reports/epyc-7452_huananzhi-h12d-8d_4x-rtx3080-20gb.md) | Huananzhi H12D-8D, four CPU host bridges, PCIe 4.0 x16 each | **works**. All six pairs passed at 26.3 GB/s each way after the engine stopped. With a model loaded the machine reset |
| [Two RTX 3080 20GB, the patch author's machine](../reports/xeon-e5-2696v4_x99_2x-rtx3080-20gb.md) | X99, Xeon E5-2696 v4 | **works**: 10.27 GB/s one way, 19.33 both ways (the original repository) |
| [Two RTX 3080 20GB](../reports/threadripper-1920x_asus-rog-zenith-extreme_2x-rtx3080-20gb.md) | ASUS ROG Zenith Extreme, Threadripper 1920X | **works**: vLLM prompts 71-115 % faster than stock (the original repository) |
| [Two RTX 3080 Ti 20GB](../reports/xeon-e5-2686v4_x99_2x-rtx3080ti-20gb.md) | X99, Xeon E5-2686 v4 | **works**: integrity test passed (the original repository) |
| [Four RTX 3080 20GB](../reports/threadripper-2950x_asrock-x399-taichi_4x-rtx3080-20gb.md) | ASRock X399 Taichi, Threadripper 2950X | **works**: two pairs checked (the original repository) |
| [Three RTX 3080 20GB on two sockets](../reports/2x-xeon-e5-2698bv3_jginyue-x99-8d3_3x-rtx3080-20gb.md) | JGINYUE X99-8D3, 2x Xeon E5-2698B v3 | **works with limits**: only the two cards on one socket (the original repository) |
| [Eight RTX 3090s](../reports/threadripper-pro-3945wx_asrock-wrx80-creator-r2_8x-rtx3090.md) | ASRock WRX80 Creator R2.0, Threadripper PRO 3945WX | **works**: all 28 pairs checked (the original repository) |
| [Two RTX 3090s](../reports/epyc-7f52_supermicro-h12ssl-i_2x-rtx3090.md) | Supermicro H12SSL-i, EPYC 7F52 | **works**: 26.4 GB/s each way (the original repository) |
| [RTX 3090 Ti + RTX 3090](../reports/ryzen7-9800x3d_msi-pro-x870-p-wifi_rtx3090ti_rtx3090-chipset.md) | MSI PRO X870-P WIFI, one card in a chipset slot | **works**, slow in one direction (the original repository) |
| [Two RTX 3090s on an Intel desktop CPU](../reports/core-i7-11700k_asus-rog-strix-z590-a-gaming-wifi_2x-rtx3090.md) | ASUS ROG STRIX Z590-A, Core i7-11700K | **not possible**: kernel reads of the other card wrong (the original repository) |
| [Two RTX 4060 Ti 16GB](../reports/core-i5-10400_asus-b460_rtx4060ti-16gb_rtx4060ti-16gb-chipset.md) | ASUS B460, one card behind the chipset | **does not work**: reads return `0xffffffff` |
| [RTX 3070 + Quadro RTX 4000 (two generations)](../reports/2x-xeon-e5-2699v3_dell-poweredge-r730_rtx3070_quadro-rtx4000.md) | Dell PowerEdge R730, two sockets | **does not work as tried**: CUDA refused the pair without the patched `libcuda` |
| [RTX 5070 Ti + RTX 5060 Ti 16 GB](../reports/amd_msi-mpg-x570_rtx5070ti_rtx5060ti-16gb.md) | MSI MPG X570, the RTX 5060 Ti at x4 | **works** with a driver patch and the chip shim: every pattern right |

### The procedure itself

| | |
|---|---|
| Whole procedure on a **fresh Ubuntu 26.04.1 install**, followed in order by a reader with only this repository (blind run) | **verified** 2026-11-23 with driver 615.71.09, after two fixes that are now in the docs; not repeated with 620.73.04 |
| Whole procedure on the original test rig (24.04 upgraded to 26.04) | **verified** 2026-11-23 with driver 615.71.09 |
| Live load + integrity test (264 cases, 1.4 TiB byte-exact, both directions) | **passed** on both RTX 30 pairs |
| RTX 3080 pair (a 12 GB and a 10 GB card, swapped in for the 3090s) | **works**: P2P on at boot, integrity test passed twice, all benchmarks run twice with the same results, same speeds as the 3090s |
| Boot install: P2P on at every boot, with Ubuntu's default udev rules and `nvidia-persistenced` | **verified** over two reboots |
| Boot install with VRAMShare's change in the same build: P2P and VRAMShare at every boot (three RTX 3090, X570) | **verified** over one reboot (2026-11-30) |
| Driver 620.73.04, the one the procedure installs now: the way up from 615.71.09, the build, the trial load, the integrity test, the boot install and a reboot (three RTX 3090, X570) | **verified** 2026-12-11. On 2026-12-18 an AI agent with only this repository followed `SETUP-WITH-AI.md` on an installed machine (an RTX 3060 + RTX 3090 on a B550), from NVIDIA's closed 580 to P2P at every boot: the integrity test `ALL PASS` on the trial load, then after one reboot `p2p-check.sh` `SETUP OK` and CUDA peer access through the shim, and after a second reboot the integrity test `ALL PASS` on the boot install; step 18 back to stock afterwards ([report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)). The procedure in order from a fresh install has not been run with 620.73.04 |
| Kernel-update and rollback steps (17-18) | step 17 **verified** for a new kernel (2026-11-30, three RTX 3090s, a second installed kernel standing in; a real kernel update through apt not run); step 18 run with `--live` back to stock (2026-11-28) |
| Security review of everything in the fork that is not NVIDIA's code | [no malicious code found](security-review.md) |
| When P2P is not possible: memory sharing with VRAMShare ([vramshare](https://github.com/Cinderella-Man/vramshare)) | **works**, not P2P: Vulkan programs, and NCCL programs through its fork (llama.cpp's CUDA backend, PyTorch DDP, vLLM; vLLM on a V100 through volta-forever): Tesla V100 with an RTX 3090, an RTX 2060 or a GTX 1070 Ti on driver 580; RTX 2060 + RTX 3060 on 580, 595 and 615. Every copy byte-exact, as fast as CUDA P2P in the same slots; results in its repository |

## Each setup in detail

### The test rig

Test rig: Ryzen 9 3900X on a B550 board (one card in the chipset x4 slot), Ubuntu 26.04.1, kernel 7.0.0-44-generic,
driver 615.71.09, CUDA 13.5. Cards: 2x RTX 3090 (24 GiB, 32 GiB BAR1); then an RTX 3080 12 GB + RTX 3080 10 GB (16 GiB
BAR1 each) in the same slots, both GA102; then an RTX 2060 6 GB (TU104, 8 GiB BAR1) + GTX 1650 SUPER 4 GB (TU116,
4 GiB BAR1), see [docs/turing.md](turing.md); then two P106-090 mining cards (GP106, Pascal) on NVIDIA's stock driver
580, see [docs/pascal-and-volta.md](pascal-and-volta.md).

### RTX 2060 + GTX 1650 SUPER, two Turing chips

Turing pair: RTX 2060 + GTX 1650 SUPER, two different chips ([docs/turing.md](turing.md)). **Works, experimental.**

- Memory windows grown from 256 MB to 8 GB and 4 GB at every boot, P2P on at boot.
- Integrity test passed twice (240 cases), benchmarks run twice, same speeds as the RTX 30 pairs.
- CUDA needs a small preload shim for two different chips.

**vLLM end to end on the Turing pair** (Qwen3, tensor parallel 2, [benchmarks/vllm](../benchmarks/vllm/README.md)):
**run**. NCCL P2P made generation 1 % faster and prompts no faster, because the GTX 1650 SUPER's compute sets the
pace. vLLM's custom all-reduce reset the machine; use `--disable-custom-all-reduce` there. Possibly caused by the two
different chips or the chipset slot, see the next section.

### Both cards reading each other's memory at once: the machine resets

Both GPUs' kernels reading each other's memory at once (Turing pair,
[troubleshooting](troubleshooting.md#the-machine-resets-data-fabric-sync-flood)): **resets the machine**.

- It resets at 36 x 512 threads (reproduced twice with `tools/p2p_patterns`, no vLLM), and is clean up to 24 x 512.
- One direction at a time, and CUDA's copy engines both ways, are clean.
- Vulkan copy engines reading both ways reset an RTX 3090 + RTX 2060 once
  ([VRAMShare](https://github.com/Cinderella-Man/vramshare), memory sharing rather than P2P).
- With CUDA, seen only on this pair of two different chips (which need the CUDA shim), with GPU0 behind the chipset:
  either may be the reason. Identical cards in the same slots: not tested yet.
- An RTX 3060 on CPU lanes with an RTX 3090 behind the same chipset, also two chips through the shim, did **not**
  reset: the pattern test was clean at 36 x 512 for 30 seconds, and vLLM's own all-reduce ran
  ([below](#rtx-3060--rtx-3090-two-different-rtx-30-chips)).
- An outside report with identical cards on an Intel B460 board saw every read through the chipset come back as
  `0xffffffff` ([troubleshooting](troubleshooting.md#peer-reads-return-0xffffffff-writes-work)), which points to the
  chipset.

### Three RTX 3090s on an X570, one behind the chipset

Three RTX 3090s on another machine, one behind the chipset at PCIe 4.0 x4, two at PCIe 4.0 x8
([docs/three-cards.md](three-cards.md)). **Works**: first as a trial load, at every boot since 2026-11-30, with
driver 620.73.04 since 2026-12-11.

- Integrity test passed on all three pairs.
- 6.60 GB/s one way and 12.75 GB/s both ways for the pairs with the chipset card, 13.1 and 16.65 GB/s between the two
  CPU-lane cards.
- With peer access between all three, the old build refused any allocation above 16352 MiB per card; `b70b69c`
  allowed 23552 MiB per card, every byte checked.
- Two of the cards' vBIOS have no Resizable BAR: geforce-bar1-resize gave all three a 32 GiB BAR1.

### RTX 2060 + RTX 3060, two generations

Two generations: RTX 2060 + RTX 3060, Turing + Ampere ([docs/mixed-generations.md](mixed-generations.md)). **Works,
experimental**, trial load only, with driver 615.71.09.

- With a patched copy of `libcuda`: CUDA peer access both ways, integrity test passed (264 cases, 1.4 TiB byte-exact)
  and NCCL `via P2P` (all-reduce 2.72 vs 1.83 GB/s).
- Without it, as root: writes through the other card's memory window with the fork's `RMPeerIoMemBar1` key, byte-exact
  both ways, a 4-byte copy in 1.8 µs instead of 13.5-18 µs.

### RTX 3060 + RTX 3090, two different RTX 30 chips

An RTX 3060 (GA106) on CPU lanes with an RTX 3090 (GA102) in the B550 chipset slot of the test rig. **Verified**:
trial load of driver 620.73.04 with the RTX 3060 opted in (`P2P_ENABLE=1`), and the chip shim
(`P2P_CHIP_IMPL_MAP=0x170:0x6:0x2`), which CUDA needs for two different chips
([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md)).

- Integrity test passed: 264 cases, 1.4 TiB byte-exact, 3.27 / 2.94 GB/s one way and 5.49 GB/s both ways at once,
  the chipset slot's limit.
- Every program used P2P: NCCL's all-reduce 2.73 against 1.84-1.89 GB/s through system RAM; llama.cpp's tensor split
  read prompts 3-4 % faster and generated up to 3 % faster; vLLM served 32 chats 3 % faster; PyTorch and Strata ran
  over it.
- The pattern that reset this board on two other pairs ran clean here. vLLM's own all-reduce ran too, 17 % slower
  than NCCL over P2P with 32 chats: pass `--disable-custom-all-reduce`.
- At every boot, with the RTX 3060's opt-in written by `p2p-enable.sh` (procedure step 16): set up by an AI agent
  with only this repository, from NVIDIA's closed 580. The integrity test passed on the trial load before the install;
  after one reboot `p2p-check.sh` said `SETUP OK`, the driver had loaded once, and CUDA paired the cards through the
  shim. After a second reboot the integrity test passed on the boot install too (264 cases, 3.28 / 2.98 GB/s).
- llama.cpp: layer split, the default, for long prompts (1.7-1.8 times tensor split's speed); tensor split with the
  RTX 3090 taking three quarters (`-ts 3/1`) for chat, where P2P adds about 20 % to prompts and 5-7 % to answers. At
  the even split P2P was 9 % slower than without
  ([which split for which job](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md#which-split-for-which-job)).
- Blender's "Distribute memory across devices" appears with the shim and splits a scene between the cards, but
  rendered 65 times slower than the RTX 3090 alone: each card reads the other's textures across the chipset link
  ([the report](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md#blender-cycles-distribute-memory)).

### Two Tesla V100s, on NVIDIA's stock driver 580

Tesla V100 pair (another machine, NVIDIA's stock driver 580, no patch; [docs/pascal-and-volta.md](pascal-and-volta.md)).
**Works** with the IOMMU in passthrough mode: integrity test passed (264 cases). Without passthrough, CUDA reported
P2P while the IOMMU silently dropped the data.

### Two P106-090s, on NVIDIA's stock driver 580

Pascal: 2x P106-090 in the test rig (NVIDIA's stock driver 580, no patch, no override;
[docs/pascal-and-volta.md](pascal-and-volta.md)). **Works**: integrity test passed (264 cases, 1.4 TiB byte-exact).
CUDA 12.4 and PyTorch 2.14.1 verified on a GTX 1070 Ti. A P106-090 mining board could not carry P2P: its switches and
chipset reject the traffic.

### Two RTX 3090s on a Huananzhi X99-F8

Outside report: two RTX 3090s with a 256 MB BAR1 on a Huananzhi X99-F8 with a Xeon E5-2690 v4, legacy boot, no
Resizable BAR setting in the BIOS ([the report](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md)).
**Works.**

- BAR1 256 MB -> 32 GB on both cards with geforce-bar1-resize, one card by resizing only and the other through `0x610`.
- Integrity test passed (264 cases, 1.4 TiB byte-exact), 10.27 GB/s each way, 19.64 GB/s both ways at once.

### RTX 3080 Ti + RTX 3090 on a Huananzhi X99-QD3

Outside report: RTX 3080 Ti + RTX 3090 on a Huananzhi X99-QD3 with a Xeon E5-2696 v4, the 3080 Ti on an OCuLink cable
at PCIe 3.0 x4; boot install with Secure Boot on (MOK-signed modules)
([the report](../reports/xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink.md)). **Works.**

- Integrity test passed (264 cases, 1.4 TiB byte-exact), 3.29 / 2.84 GB/s one way and 3.46 GB/s both ways, the x4
  link's limit; latency 13.4-15.0 -> 1.0-1.1 µs.
- NCCL with `NCCL_P2P_LEVEL=PHB` was slower than through system RAM for large messages.
- After the integrity test the RTX 3090 stayed in P2 at about 165 W until a reboot
  ([troubleshooting](troubleshooting.md#after-the-integrity-test-a-card-stays-in-p2-at-full-clocks)).

### Three RTX 3090s on a Supermicro H12SSL-i, EPYC 7302

Outside report: three RTX 3090s on a Supermicro H12SSL-i with an AMD EPYC 7302 (one socket), each card on its own CPU
root port at PCIe 4.0 x16
([the report](../reports/epyc-7302_supermicro-h12ssl-i_3x-rtx3090.md),
[geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1)). **Works**: a trial load
first, then at every boot through the reporter's own service.

- llama.cpp in tensor split, built with NCCL: prompts 3.2x and generation +7 % with `NCCL_P2P_LEVEL=PHB` or `SYS`,
  against NCCL through system RAM; without the variable NCCL stayed on system RAM. Against llama.cpp's default layer
  split: generation +69 %, prompts level.
- `NCCL_P2P_READ_ENABLE=1` made prompts 45 % slower there.
- Integrity test passed on all three pairs (4.1 TiB byte-exact), 26.4 GB/s one way and 51.2 GB/s both ways.

### Four RTX 2080 Ti on an Intel X79 board

Outside report: four RTX 2080 Ti (TU102) on an Intel X79 board with a Xeon E5-2680 v2
([the report](../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md)). **Works.**

- Integrity test passed on all six pairs, 3.1-5.2 GB/s one way, 10.4 GB/s both ways.
- Needed a boot option for the board's 64-bit address window.
- With peer access between all four cards at once, each card could use only about 5.3 of its 11 GB: a limit of the
  patched driver with three or more cards, changed since in fork commit `b70b69c`, confirmed on three RTX 3090s
  ([three cards](../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md);
  [troubleshooting](troubleshooting.md#three-or-more-cards-cudamalloc-runs-out-of-memory-with-peer-access-between-all-of-them)).

### Five RTX 2080 Ti 22 GB in a four-socket HP DL580 Gen9

Outside report: five RTX 2080 Ti 22 GB in a four-socket HP DL580 Gen9 with Xeon E7-8890 v4
([the report](../reports/4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md)). **Works, but
slower than system RAM between sockets.**

- Byte-exact over NVLink and between two sockets, but between sockets peer writes ran at 0.23 GB/s, about 25 times
  slower than copies through system RAM.
- NVIDIA's own driver refuses P2P between sockets on these CPUs; the patched driver did not, and from fork commit
  `acd74cf` it does too (that refusal has not run on a machine with two sockets yet)
  ([troubleshooting](troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory)).

### RTX 2070 + RTX 3060 on an AMD X570 board

Outside report: RTX 2070 8 GB (Turing, TU106) + RTX 3060 12 GB (Ampere) on an AMD X570 board, the patched copy of
`libcuda` ([the report](../reports/ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md),
[#6](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/6)). **Works.**

- CUDA peer access both ways, 6.59 GB/s each way from the chipset's PCIe 4.0 x4 slot (4.07 / 3.91 GB/s on the stock
  driver), a 4-byte copy in 8.5 / 5.7 µs (19.9 / 20.5), NCCL `via P2P/direct pointer`, still on after a cold reboot.
- Byte-exact by the reporter's own SHA-256 checks; the integrity test was not reported.
- Needed `iommu=pt`.

### Three RTX A2000 12GB on an Intel Z390

Outside report: three RTX A2000 12GB on an Intel Z390, one card in the CPU slot, two in chipset slots (NVIDIA's stock
driver 580; [docs/boards.md](boards.md),
[issue #5](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/5)).

- **Works between the CPU-slot card and either chipset card** (byte-exact).
- **Between the two chipset cards every write is lost**, with no error, while `nvidia-smi topo -p2p r` says `OK`.
- The same on the test rig's AMD B550 with VRAMShare: two cards behind one chipset cannot reach each other.
- An AMD X570 behaved differently in another outside report: two RTX 3060s behind its chipset passed the
  integrity test ([below](#three-rtx-3060s-two-different-chips-on-a-gigabyte-x570-ud)).

### RTX 5080 + RTX 5060 Ti 16 GB on an ASUS X670E

Outside report: RTX 5080 + RTX 5060 Ti 16 GB (Blackwell) on an ASUS X670E, the 5060 Ti on an M.2 adapter at PCIe 5.0
x4; NVIDIA's 620.73.04 with [QuixiAI's P2P patch](https://github.com/QuixiAI/open-gpu-kernel-modules), not this guide's
driver ([issue #4](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/4)). **P2P offered both
ways, data not checked yet.**

- `NS` on the stock driver, `OK` with the patch, BAR1 16384 MiB on both cards, as large as their memory.
- On a 16 GB RTX 5060 Ti in another report that same `OK` came with every copy losing its data until static BAR1 was
  forced ([troubleshooting](troubleshooting.md#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data)).
- In the same issue a second reader, [Billith](https://github.com/Billith), reported P2P enabled on an RTX 5070 Ti +
  RTX 5060 Ti (the pair of [the section below](#rtx-5070-ti--rtx-5060-ti-16-gb-on-an-asus-b850)) on an MSI MPG X570,
  through the same driver patch
  ([their comment](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/4#issuecomment-7422653763),
  with the details in a file attached there). The RTX 5070 Ti is in a PCIe 4.0 x16 slot, the RTX 5060 Ti in a PCIe
  4.0 x4 slot. Static BAR1 was forced on each card, with `RMIncreaseRsvdMemorySizeMB` 24 on the RTX 5070 Ti and 18
  on the RTX 5060 Ti. The chip shim worked in either direction (`0x1b0:0x3:0x6` or `0x1b0:0x6:0x3`).
  `tools/p2p_patterns` printed `DATA OK` in every mode, at 4.3-6.5 GB/s, which is what the x4 slot carries. They did not
  set `RMPcieP2PType`: their driver patch sets the kind of P2P in its code.

### Four RTX 3090s behind a PEX88096 switch on an ASRock X470

Outside report: four RTX 3090s on a Broadcom PEX88096 PCIe 4.0 switch card in the CPU slot of an ASRock X470 Taichi
Ultimate with a Ryzen 9 3950X; this guide's patched driver
([the report](../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md),
[issue #7](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/7)). **Works: P2P offered on all
six pairs; speed and data checked on the pairs named below.**

- 26.36 GB/s each way and 52.20 GB/s both ways on the pairs measured. That is more than the switch's PCIe 3.0 link to
  the CPU carries: the copies stay inside the switch.
- Integrity test passed on three of the six pairs (1.4 TiB byte-exact each).
- vLLM with the model over all four cards: 21.1 -> 96.1 tokens/s for one user, 145.7 -> 4,338 for a 10K-token
  prompt. The switch replaced two cards' PCIe 2.0 x1 link at the same time, so P2P's share of that was not measured.
- Behind the switch the memory windows took three extra steps, geforce-bar1-resize's layout module among them
  ([the report](../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md)).

### RTX 5070 Ti + RTX 5060 Ti 16 GB on an ASUS B850

Outside report: an RTX 5070 Ti and an RTX 5060 Ti (Blackwell, two different chips), both 16 GB, both on CPU lanes at
PCIe 5.0 x8, on an ASUS ProArt B850-CREATOR with a Ryzen 5 9600X; NVIDIA's own driver 620.85.02, no patch
([the report](../reports/ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md),
[issue #8](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/8)). **Works: data checked with
`tools/p2p_patterns`, every test `DATA OK` both ways, 18-21 GB/s.**

- It took three settings: static BAR1, the BAR1 kind of P2P (`RMPcieP2PType=1`), and the chip-ID shim for CUDA.
- With static BAR1 but without `RMPcieP2PType=1`: `OK`, and every copy wrong at 51-72 GB/s
  ([troubleshooting](troubleshooting.md#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data)).
- llama.cpp in tensor split: prompts 7 % faster with P2P, generation the same.
- This guide's integrity test was not run: it needs the guide's patched driver.

### RTX 3060 + RTX 3090 on an Intel Core i9-10900KF

A reader's machine ([issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10)), run by
me over SSH: an RTX 3060 12 GB and an RTX 3090 24 GB, each in a CPU slot of a Core i9-10900KF at PCIe 3.0 x8, this
guide's patched driver 620.73.04 ([the report](../reports/core-i9-10900kf_alienware-0n43jm_rtx3060_rtx3090.md)).
**P2P: not possible, on any driver.**

- Writes from one card into the other crossed at 6.6 GB/s, every word right; every word read across came back as
  `0xffffffff`, with no error. CUDA's peer access needs both.
- The patched driver refused the pair (`TNS` both ways), as designed, with no error in the kernel log.
- Forced to allow writes only (`ForceP2P=0x10`), the driver said `OK` for writes, but CUDA still gave no peer access
  and NCCL went through system RAM.
- VRAMShare, which writes only on such a CPU: NCCL 1.5 times as fast as through system RAM, llama.cpp's tensor split
  11-13 % faster on prompts of a dense 27B model, every result right ([intel.md](intel.md)).

### Two RTX 5090s on an ASUS Pro WS TRX50-SAGE WIFI

Outside report: two RTX 5090s (Blackwell, 32 GB), both on CPU lanes (PCIe 5.0 x16 and x8), on an ASUS Pro WS
TRX50-SAGE WIFI with a Threadripper 9960X; NVIDIA's own driver 615.71.09, no patch, Secure Boot on
([the report](../reports/threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md),
[issue 11](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/11)). **Works: data checked with `tools/p2p_patterns`, every test `DATA OK` both ways, 25-28 GB/s.**

- Settings: `ForceP2P=0x11`, the BAR1 kind of P2P (`RMForceP2PType=1;RMPcieP2PType=1`) and static BAR1 on each card.
  No reserved-memory setting, and no shim: both cards are the same chip.
- Both cards reading each other's memory at once (`rbi`) ran clean, and the machine did not reset.
- vLLM, one model across both cards: 21-24 % more tokens per second for 8 and 32 users at once, the first token
  13-21 % sooner, one user's generation 8 % faster.
- A training job cut in two pipeline stages gained nothing: its transfers already ran beside the compute.
- The options took effect only once the initramfs was rebuilt
  ([troubleshooting](troubleshooting.md#driver-options-do-nothing-after-a-reboot)).
- This guide's integrity test was not run: it needs the guide's patched driver.

### Four RTX 3060s behind a PEX8749 switch on an ASUS B650

Outside report: three RTX 3060s on the GA106 chip and one on the GA104, all behind a PEX8749 PCIe 3.0 switch card in
the CPU slot of an ASUS PRIME B650-PLUS; this guide's patched driver 615.71.09 with the opt-in
([the report](../reports/ryzen5-9600_asus-prime-b650-plus_3x-rtx3060-ga106-pex8749_rtx3060-ga104-pex8749.md), [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3)).
**The three GA106 pairs work; the GA104 got no CUDA peer access with them.**

- Integrity test passed on the three GA106 pairs, 6.59 GB/s each way.
- CUDA refused the three GA106 + GA104 pairs: two different chips. The chip shim was not tried here; on the X570 below
  it made such pairs work.

### Two RTX 3060s (GA104) on an MSI B550-A PRO

Outside report: two RTX 3060s on the GA104 chip, one in the B550's chipset slot (PCIe 3.0 x4), one in the CPU slot;
this guide's patched driver 620.73.04 with the opt-in ([the report](../reports/ryzen5-3600_msi-b550-a-pro_rtx3060-ga104_rtx3060-ga104-chipset.md),
[geforce-dynbar1-p2p#5](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/5)). **Works: integrity test passed, at the chipset slot's speed.**

- 3.28 and 2.70 GB/s one way, 5.21 GB/s both ways at once.
- In the reader's HyperQwen server, P2P gave 20 % more tokens per second with 96 clients.

### Three RTX 3060s, two different chips, on a Gigabyte X570 UD

Outside report: one RTX 3060 on the GA106 chip and two on the GA104, two of them in the X570's chipset slots, one in
the CPU slot; this guide's patched driver 620.73.04 with the opt-in and the chip shim
([the report](../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md), [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7739457931)). **Works: integrity test passed on
every pair.**

- The shim with `P2P_CHIP_IMPL_MAP=0x170:0x6:0x4` gave CUDA peer access between the GA106 and the GA104s
  ([procedure step T5](procedure.md#t5-cuda-and-the-integrity-test)).
- **The two cards behind the chipset passed too**, at 6.45 GB/s. On an Intel Z390 and an AMD B550 two cards behind one
  chipset got nothing through.
- NCCL used P2P between all three cards only with the shim and `NCCL_P2P_LEVEL=PHB` together: a 16 MiB all-reduce
  took 22 % less time.
- A 35B vision model (HyperQwen on vLLM) ran split across all three cards over P2P, with the shim.
- After the GA106 went out for a third GA104, the two chipset cards (now both GA104) passed again, without the shim
  ([that layout](#three-rtx-3060s-ga104-two-behind-the-chipset-of-a-gigabyte-x570-ud)).

### Three RTX 3060s (GA104), two behind the chipset of a Gigabyte X570 UD

Outside report: the machine above with its GA106 swapped for a third GA104, so all three cards are one chip; two of
them in the X570's chipset slots, one in the CPU slot; this guide's patched driver 620.73.04 with the opt-in, no shim
([the report](../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_2x-rtx3060-ga104-chipset.md), [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7817054173)).
**Works: integrity test passed on the two chipset cards.**

- The two chipset cards passed without the shim, at 6.45 GB/s each way.
- llama.cpp split across them (Qwen3.6-35B-A3B, tensor split): prompts 14 % faster over P2P than through system
  RAM, generation 4 % faster.
- VRAMShare's NCCL fork ([procedure step 15](procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p)) with nothing
  set: generation another 7 % faster, prompts level, 4 % less GPU energy per token.

### Six RTX 2080 Ti 22 GB behind a PEX88064 switch on a Huananzhi X99-F8

Outside report: six RTX 2080 Ti 22 GB (Turing, TU102), all behind a Broadcom PEX88064 switch card at PCIe 3.0 x8, with
three NVLink bridges; this guide's patched driver 620.73.04 installed at every boot, IOMMU off
([the report](../reports/xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064.md), [issue 12](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/12)). **Works with limits: a card locks under long transfers.**

- P2P offered on all 15 pairs: the first Turing machine on driver 620. The integrity test was not run.
- llama.cpp split across all six (Qwen4-35B-A3B, tensor split) at `-ub 768`: generation about a third faster than
  through system RAM, long prompts 25-42 % faster, for hours.
- At `-ub 1024` a card locked (`TLB invalidation failed`, then `GPU is probably locked`) and needed a reboot; so did
  P2P over the NVLink bridges only, even at `-ub 768`
  ([troubleshooting](troubleshooting.md#a-card-locks-under-long-p2p-transfers-tlb-invalidation-failed-then-gpu-is-probably-locked)).

<a id="when-p2p-is-not-possible-what-drmshare-tested"></a>
## When P2P is not possible: what VRAMShare tested

The cases the [README](../README.md#when-p2p-is-not-possible-vramshare) sends to VRAMShare, each with what VRAMShare tested.

| Your situation | Why P2P does not fit | VRAMShare, tested |
|---|---|---|
| A Tesla V100 with a GeForce card | the V100 runs only on NVIDIA's closed driver 580 (this guide's patched driver cannot run it), and CUDA refuses peer access between two architectures | V100 + RTX 3090, V100 + RTX 3080, V100 + RTX 2060, V100 + GTX 1070 Ti, on 580 |
| A Pascal card (GTX 10, P106) with a card of another generation | the same: Pascal runs only on 580, and CUDA refuses peer access between two architectures | Volta + Pascal (V100 + GTX 1070 Ti); Ampere + Pascal (RTX 3060 + GTX 1070 Ti: llama.cpp's prompts on the RTX 3060 through VRAMShare's CUDA layer); Pascal with Turing not tested |
| Two generations of Turing or newer (for example RTX 2060 + RTX 3060), on NVIDIA's stock driver | the routes of [mixed-generations.md](mixed-generations.md) need this guide's patched driver, plus a patched copy of `libcuda` or root | RTX 2060 + RTX 3060 on 580, 595 and 615 |
| Any cards in two slots of an Intel Core CPU (desktop or laptop) | the CPU passes writes between its slots but not reads, and CUDA's peer access needs both: no driver gives P2P there ([intel.md](intel.md)) | RTX 3060 + RTX 3090 on a Core i9-10900KF, writes only: NCCL 1.5x, llama.cpp's tensor split +7 to +13 % on prompts, PyTorch training +6.5 %, every result right |
| Your program uses Vulkan, not CUDA (llama.cpp's Vulkan backend) | P2P only reaches CUDA programs | llama.cpp tensor parallel with the all-reduce through shared video memory: same results; faster on V100 + RTX 3090 (prompts +18 %), not on RTX 2060 + RTX 3060. Together with this guide's patched driver: tested, in one build ([procedure step 16c](procedure.md#16c-vramshare-too-one-build-one-install)) |

VRAMShare does not get around the board: where the board does not carry peer traffic (the switches of mining boards),
nothing arrives either way ([docs/boards.md](boards.md)).
