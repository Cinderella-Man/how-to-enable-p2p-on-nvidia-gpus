# Reports: every machine tried, one file each

- **What you find here:** every machine and set of cards that P2P was tried on, mine and readers', working or not,
  one file each. Each file says what worked and what failed, with the numbers, the board and the slots, and what was
  not tested. Thank you to everyone who sent a report.
- **How to find a machine like yours:** the file names say the hardware: `<cpu>_<board>_<card>_<card>.md`. Search this
  page for your card (`rtx3090`, `rtx3060`, `tesla-v100`) or your board or chipset (`b550`, `x570`, `x99`). A suffix
  says where a card sits when it is not a CPU-lane slot: `-chipset` (behind the board's chipset), `-oculink`, `-m2`,
  `-riser`, or the PCIe switch it sits behind (`-pex8749`, `-pex88096`, `-asm1184e`). `2x-` counts equal cards.
- **Add yours:** what to gather and how: [TEMPLATE.md](TEMPLATE.md); then [add your report](#add-your-report).
- **What to read first:** [compatibility.md](../docs/compatibility.md) answers "will it work with my cards" in one
  table, and [boards.md](../docs/boards.md) "will it work on my board". This folder has the stories behind them.

## Works

| Report | Cards | CPU, board | Slots, switches, cables | Result | From |
|---|---|---|---|---|---|
| [amd_msi-mpg-x570_rtx5070ti_rtx5060ti-16gb](amd_msi-mpg-x570_rtx5070ti_rtx5060ti-16gb.md) | RTX 5070 Ti + RTX 5060 Ti 16 GB | AMD, MSI MPG X570 | the RTX 5060 Ti in a PCIe 4.0 x4 slot | a driver patch, static BAR1 and the chip shim; every pattern right; llama.cpp with NCCL prompts +16 % | [issue 4](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/4) |
| [epyc-7302_supermicro-h12ssl-i_3x-rtx3090](epyc-7302_supermicro-h12ssl-i_3x-rtx3090.md) | 3x RTX 3090 | EPYC 7302, Supermicro H12SSL-i | every card at x16 on CPU lanes | every pair checked, 26.4 GB/s each way; llama.cpp tensor split generates 69 % faster than layer split | [geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1) |
| [epyc-7452_huananzhi-h12d-8d_4x-rtx3080-20gb](epyc-7452_huananzhi-h12d-8d_4x-rtx3080-20gb.md) | 4x RTX 3080 20 GB | EPYC 7452, Huananzhi H12D-8D | four CPU host bridges, PCIe 4.0 x16 each | all six pairs passed at 26.3 GB/s each way after the engine stopped. With a model loaded the machine reset | [geforce-dynbar1-p2p#8](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/8) |
| [epyc-7f52_supermicro-h12ssl-i_2x-rtx3090](epyc-7f52_supermicro-h12ssl-i_2x-rtx3090.md) | 2x RTX 3090 | EPYC 7F52, Supermicro H12SSL-i | CPU lanes | 26.4 GB/s each way, 2.4x system RAM; one card needed the 0x610 route | [noon-at-cgn#8](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/8) |
| [ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset](ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md) | 3x RTX 3060 (one GA106, two GA104) | Ryzen 5 3600, Gigabyte X570 UD | two cards behind the chipset | with the chip shim; every pair checked, the two chipset cards included | [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3) |
| [ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_2x-rtx3060-ga104-chipset](ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_2x-rtx3060-ga104-chipset.md) | 3x RTX 3060 (GA104) | Ryzen 5 3600, Gigabyte X570 UD | two cards behind the chipset (PCIe 4.0 x4 each), one in the CPU slot | no shim needed; the chipset pair checked; llama.cpp prompts +14 % over system RAM, generation +4 %, +7 % more with the NCCL fork | [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7817054173) |
| [ryzen5-3600_msi-b550-a-pro_rtx3060-ga104_rtx3060-ga104-chipset](ryzen5-3600_msi-b550-a-pro_rtx3060-ga104_rtx3060-ga104-chipset.md) | 2x RTX 3060 (GA104) | Ryzen 5 3600, MSI B550-A PRO | one card in the chipset slot | integrity test passed at the chipset slot's 3 GB/s | [geforce-dynbar1-p2p#5](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/5) |
| [ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb](ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md) | RTX 5070 Ti + RTX 5060 Ti 16 GB | Ryzen 5 9600X, ASUS ProArt B850-CREATOR WIFI NEO | both on CPU lanes (x8) | NVIDIA's own driver with three settings and the chip shim; every copy checked; llama.cpp prompts +7 % | [issue 8](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/8) |
| [ryzen7-5700x_asus-tuf-gaming-b450-plus-ii_tesla-v100-32gb_tesla-v100-32gb-chipset](ryzen7-5700x_asus-tuf-gaming-b450-plus-ii_tesla-v100-32gb_tesla-v100-32gb-chipset.md) | 2x Tesla V100 PCIe 32 GB | Ryzen 7 5700X, ASUS TUF GAMING B450-PLUS II | one card in the chipset slot (PCIe 2.0 x4) | NVIDIA's stock driver 580; data lost until the IOMMU was in passthrough mode | another machine of mine |
| [ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset](ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md) | RTX 2070 + RTX 3060 (two generations) | Ryzen 7 5800X, ASUS TUF GAMING X570-PRO | the RTX 3060 in the chipset slot | 6.59 GB/s each way, the chipset slot's limit; needed iommu=pt | [issue 6](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/6) |
| [ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset](ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset.md) | RTX 2060 + GTX 1650 SUPER (two Turing chips) | Ryzen 9 3900X, MSI MPG B550 GAMING PLUS | the RTX 2060 in the chipset slot | with the chip shim and grown memory windows; vLLM's own all-reduce reset the machine | my test rig |
| [ryzen9-3900x_msi-mpg-b550-gaming-plus_p106-090_p106-090-chipset](ryzen9-3900x_msi-mpg-b550-gaming-plus_p106-090_p106-090-chipset.md) | 2x P106-090 | Ryzen 9 3900X, MSI MPG B550 GAMING PLUS | one card in the chipset slot, both at PCIe 1.0 x4 | NVIDIA's stock driver 580, nothing forced; integrity test passed | my test rig |
| [ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx2060-chipset](ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx2060-chipset.md) | RTX 2060 + RTX 3060 (two generations) | Ryzen 9 3900X, MSI MPG B550 GAMING PLUS | the RTX 2060 in the chipset slot | through a patched copy of libcuda; NCCL 2.74 against 1.92 GB/s | my test rig |
| [ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset](ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md) | RTX 3060 + RTX 3090 (two RTX 30 chips) | Ryzen 9 3900X, MSI MPG B550 GAMING PLUS | the RTX 3090 in the chipset slot | with the opt-in and the chip shim, also at every boot (set up by an AI agent); llama.cpp +3-4 %, vLLM +3 %; vLLM's own all-reduce ran but 17 % slower | my test rig |
| [ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3080-10gb_rtx3080-12gb-chipset](ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3080-10gb_rtx3080-12gb-chipset.md) | RTX 3080 12 GB + RTX 3080 10 GB | Ryzen 9 3900X, MSI MPG B550 GAMING PLUS | the 12 GB card in the chipset slot | same numbers as the RTX 3090 pair; integrity test passed twice | my test rig |
| [ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3090_rtx3090-chipset](ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3090_rtx3090-chipset.md) | 2x RTX 3090 | Ryzen 9 3900X, MSI MPG B550 GAMING PLUS | one card in the chipset slot (PCIe 3.0 x4) | the machine this guide was written on; copies both ways +58 %, NCCL +46 %, every byte checked | my test rig |
| [ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096](ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md) | 4x RTX 3090 | Ryzen 9 3950X, ASRock X470 Taichi Ultimate | all four behind a PEX88096 PCIe 4.0 switch | all six pairs, 26.36 GB/s each way; vLLM 21 -> 96 tokens/s for one user (with the new switch) | [issue 7](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/7) |
| [ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090](ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090.md) | 2x RTX 3090 | Ryzen 9 5900X, Gigabyte X570 AORUS ULTRA | both on CPU lanes (x8) | vLLM +10 % for one chat, +26-36 % for many with its own all-reduce; SeedVR2 13-36 % less time | another machine of mine |
| [ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset](ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md) | 3x RTX 3090 | Ryzen 9 5900X, Gigabyte X570 AORUS ULTRA | one card in the chipset slot (x4), two on CPU lanes (x8) | every pair checked; llama.cpp prompts +24 % over NCCL through system RAM; driver 620 verified | another machine of mine |
| [ryzen9-5950x_asus-rog-strix-x570-f-gaming_2x-rtx3090](ryzen9-5950x_asus-rog-strix-x570-f-gaming_2x-rtx3090.md) | 2x RTX 3090 | Ryzen 9 5950X, ASUS ROG STRIX X570-F GAMING | both on CPU lanes, PCIe 4.0 x8 each | vLLM generated 12-24 % faster per user with its own all-reduce | [geforce-dynbar1-p2p#6](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/6) |
| [threadripper-1920x_asus-rog-zenith-extreme_2x-rtx3080-20gb](threadripper-1920x_asus-rog-zenith-extreme_2x-rtx3080-20gb.md) | 2x RTX 3080 20GB | Threadripper 1920X, ASUS ROG Zenith Extreme | two CPU root controllers, x16 each | vLLM tensor parallel prompts 71-115 % faster than stock | [noon-at-cgn#1](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/1) |
| [threadripper-2950x_asrock-x399-taichi_4x-rtx3080-20gb](threadripper-2950x_asrock-x399-taichi_4x-rtx3080-20gb.md) | 4x RTX 3080 20GB | Threadripper 2950X, ASRock X399 Taichi | two at x8, two at x16 | two pairs checked, 6.6 GB/s each way | [noon-at-cgn#3](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/3) |
| [threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090](threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md) | 2x RTX 5090 | Threadripper 9960X, ASUS Pro WS TRX50-SAGE WIFI | both on CPU lanes (x16 and x8) | NVIDIA's own driver; every copy checked, 25-28 GB/s; vLLM +21-24 % for many users | [issue 11](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/11) |
| [threadripper-pro-3945wx_asrock-wrx80-creator-r2_8x-rtx3090](threadripper-pro-3945wx_asrock-wrx80-creator-r2_8x-rtx3090.md) | 8x RTX 3090 | Threadripper PRO 3945WX, ASRock WRX80 Creator R2.0 | not reported | all 28 pairs checked, 13-26 GB/s one way; address space raised per root bridge | [noon-at-cgn#7](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/7) |
| [xeon-e5-1680v2_huananzhi-x79-zhizun_2x-rtx3060-ga106](xeon-e5-1680v2_huananzhi-x79-zhizun_2x-rtx3060-ga106.md) | 2x RTX 3060 12 GB (GA106) | Xeon E5-1680 v2, Huananzhi X79 ZHIZUN | both on CPU lanes, PCIe 3.0 x16 | 10.29 / 10.28 GB/s, NCCL 21 % faster at 1 GiB than on the stock driver | [issue 21](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/21) and [geforce-dynbar1-p2p#7](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/7) |
| [xeon-e5-2680v2_x79_4x-rtx2080ti](xeon-e5-2680v2_x79_4x-rtx2080ti.md) | 4x RTX 2080 Ti | Xeon E5-2680 v2, Intel X79 | not reported | every pair checked; llama.cpp tensor split faster, vLLM and ComfyUI not | [issue 2](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/2) |
| [xeon-e5-2686v4_x99_2x-rtx3080ti-20gb](xeon-e5-2686v4_x99_2x-rtx3080ti-20gb.md) | 2x RTX 3080 Ti 20GB | Xeon E5-2686 v4, X99 | CPU root ports | integrity test passed, 10.27 GB/s each way | [noon-at-cgn#2](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/2) |
| [xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090](xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md) | 2x RTX 3090 | Xeon E5-2690 v4, Huananzhi X99-F8 | each on its own CPU root port | no Resizable BAR in the BIOS: windows grown by geforce-bar1-resize; 10.27 GB/s each way | [noon-at-cgn#5](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/5) |
| [xeon-e5-2696v4_x99_2x-rtx3080-20gb](xeon-e5-2696v4_x99_2x-rtx3080-20gb.md) | 2x RTX 3080 20GB | Xeon E5-2696 v4, X99 | each on its own CPU root port | the patch author's machine: 10.27 GB/s one way, 19.33 both ways | [the original README](https://github.com/noon-at-cgn/geforce-dynbar1-p2p) |

## Works with limits

| Report | Cards | CPU, board | Slots, switches, cables | Result | From |
|---|---|---|---|---|---|
| [2x-xeon-e5-2698bv3_jginyue-x99-8d3_3x-rtx3080-20gb](2x-xeon-e5-2698bv3_jginyue-x99-8d3_3x-rtx3080-20gb.md) | 3x RTX 3080 20GB | 2x Xeon E5-2698B v3, JGINYUE X99-8D3 | two cards on one socket, one on the other | P2P between the two cards on one socket only | [noon-at-cgn#6](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/6) |
| [2x-xeon_x99_4x-tesla-p40](2x-xeon_x99_4x-tesla-p40.md) | 4x Tesla P40 | 2x Xeon, dual-socket X99 | two cards on each socket | NVIDIA's stock driver; inside each socket's pair, only with iommu=pt; not across sockets | [issue 1](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/1) |
| [4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb](4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md) | 5x RTX 2080 Ti 22 GB | 4x Xeon E7-8890 v4, HP ProLiant DL580 Gen9 | each on its own CPU root port, over four sockets | byte-exact, but between sockets about 25 times slower than system RAM | [issue 3](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/3) |
| [core-i3-9100f_z390_rtx-a2000-12gb_rtx-a2000-12gb-chipset_rtx-a2000-12gb-chipset-riser](core-i3-9100f_z390_rtx-a2000-12gb_rtx-a2000-12gb-chipset_rtx-a2000-12gb-chipset-riser.md) | 3x RTX A2000 12GB | Core i3-9100F, Intel Z390 | two cards behind the chipset (one on an x1 riser) | pairs with the CPU-slot card byte-exact; between the two chipset cards every write lost | [issue 5](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/5) |
| [ryzen5-9600_asus-prime-b650-plus_3x-rtx3060-ga106-pex8749_rtx3060-ga104-pex8749](ryzen5-9600_asus-prime-b650-plus_3x-rtx3060-ga106-pex8749_rtx3060-ga104-pex8749.md) | 4x RTX 3060 (three GA106, one GA104) | Ryzen 5 9600, ASUS PRIME B650-PLUS | all four behind a PEX8749 PCIe 3.0 switch | the three GA106 pairs passed at 6.59 GB/s; the GA104 refused by CUDA (shim not tried) | [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3) |
| [ryzen7-9800x3d_msi-mag-x870-tomahawk-wifi_rtx5080_rtx5060ti-8gb-chipset](ryzen7-9800x3d_msi-mag-x870-tomahawk-wifi_rtx5080_rtx5060ti-8gb-chipset.md) | RTX 5080 + RTX 5060 Ti 8 GB | Ryzen 7 9800X3D, MSI MAG X870 TOMAHAWK WIFI | RTX 5080 on CPU lanes, RTX 5060 Ti behind the chipset at PCIe 4.0 x4 | with the chip shim, 2.46 GB/s into the chipset card and 6.17 GB/s out. With P2P on, Basalt read about 70 % fewer tokens/s at 32K and 64K than with it off | [issue 22](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/22) |
| [ryzen7-9800x3d_msi-pro-x870-p-wifi_rtx3090ti_rtx3090-chipset](ryzen7-9800x3d_msi-pro-x870-p-wifi_rtx3090ti_rtx3090-chipset.md) | RTX 3090 Ti + RTX 3090 | Ryzen 7 9800X3D, MSI PRO X870-P WIFI | the RTX 3090 in a chipset slot (x4) | integrity test passed; into the chipset card 2.24 GB/s, slower than system RAM | [noon-at-cgn#10](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/10) |
| [xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064](xeon-e5-2695v4_huananzhi-x99-f8_6x-rtx2080ti-22gb-pex88064.md) | 6x RTX 2080 Ti 22 GB | Xeon E5-2695 v4, HUANZHI X99-F8 GAMING | all six behind a PEX88064 switch, PCIe 3.0 x8 each; three NVLink bridges | patched driver 620.73.04: P2P on all 15 pairs, llama.cpp a third faster than through system RAM at `-ub 768`; at `-ub 1024` a card locks (data not checked) | [issue 12](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/12) |
| [xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink](xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink.md) | RTX 3080 Ti + RTX 3090 | Xeon E5-2696 v4, Huananzhi X99-QD3 | the RTX 3080 Ti on an OCuLink cable, PCIe 3.0 x4 | every byte checked; the x4 link sets the speed, NCCL slower with P2P for large messages | [noon-at-cgn#4](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/4) |

## Does not work

| Report | Cards | CPU, board | Slots, switches, cables | Result | From |
|---|---|---|---|---|---|
| [2x-xeon-e5-2699v3_dell-poweredge-r730_rtx3070_quadro-rtx4000](2x-xeon-e5-2699v3_dell-poweredge-r730_rtx3070_quadro-rtx4000.md) | RTX 3070 + Quadro RTX 4000 (two generations) | 2x Xeon E5-2699 v3, Dell PowerEdge R730 | on two sockets | CUDA refused the two generations (the patched libcuda not tried); driver clean | [geforce-dynbar1-p2p#2](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/2) |
| [celeron-3865u_sunrise-point-lp_8x-p106-090-asm1184e_p106-090-chipset](celeron-3865u_sunrise-point-lp_8x-p106-090-asm1184e_p106-090-chipset.md) | 9x P106-090 | Celeron 3865U, a mining board | behind two ASM1184e PCIe switches, x1 links | the driver said yes, nothing arrived | a mining box of mine |
| [core-i5-10400_asus-b460_rtx4060ti-16gb_rtx4060ti-16gb-chipset](core-i5-10400_asus-b460_rtx4060ti-16gb_rtx4060ti-16gb-chipset.md) | 2x RTX 4060 Ti 16GB | Core i5-10400, ASUS B460 | one card behind the chipset | writes arrive, every read returns 0xffffffff | an outside report |
| [core-i7-11700k_asus-rog-strix-z590-a-gaming-wifi_2x-rtx3090](core-i7-11700k_asus-rog-strix-z590-a-gaming-wifi_2x-rtx3090.md) | 2x RTX 3090 | Core i7-11700K, ASUS ROG STRIX Z590-A GAMING WIFI | both on CPU root ports | kernel reads of the other card returned wrong data; writes byte-exact | [noon-at-cgn#9](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/9) |
| [core-i9-10900kf_alienware-0n43jm_rtx3060_rtx3090](core-i9-10900kf_alienware-0n43jm_rtx3060_rtx3090.md) | RTX 3060 + RTX 3090 | Core i9-10900KF, Alienware 0N43JM | both on CPU root ports (x8 each) | an Intel desktop CPU passes writes between its slots, not reads; the driver refuses the pair | [issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10) |

## Not checked yet

| Report | Cards | CPU, board | Slots, switches, cables | Result | From |
|---|---|---|---|---|---|
| [ryzen7-7800x3d_asus-x670e-gene_rtx5080_rtx5060ti-16gb-m2](ryzen7-7800x3d_asus-x670e-gene_rtx5080_rtx5060ti-16gb-m2.md) | RTX 5080 + RTX 5060 Ti 16 GB | Ryzen 7 7800X3D, ASUS X670E Gene | the RTX 5060 Ti on an M.2 adapter (PCIe 5.0 x4) | P2P offered both ways with a driver patch; data not checked | [issue 4](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/4) |

## Asked, not run

- [Issue 9](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/9): two Tesla T4s on Kaggle.
  Not possible there: the guide needs root on the machine, and a Kaggle notebook runs inside its VM. NVIDIA's own
  driver may already offer P2P between data-centre cards: `nvidia-smi topo -p2p r` shows it.

<a id="add-your-report"></a>
## Add your report

Tell me how it went on your cards and your board, working or not. A failure is as useful as a success: it saves the
next owner of the same board an evening.

- **What to gather**, why each thing matters and the command that shows it: [TEMPLATE.md](TEMPLATE.md). It has the
  report's shape to copy, too.
- **The quick way:** `python3 tools/which-setup.py --test --report`, run in this repository's folder, prints most of
  it as a report, with a file name. Fill in the lines in `[brackets]`.
- **Send it** as [a new issue](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/new?template=report.yml):
  the form asks for the CPU, the board, each card and its slot, any PCIe switch, splitter, riser or cable, the driver,
  the result, and what you ran.

Your machine then gets a file in this folder, named after its hardware, a row in the tables above, and a row in
[compatibility.md](../docs/compatibility.md).
