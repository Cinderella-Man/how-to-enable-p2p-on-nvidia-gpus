<a id="outside-reports"></a>
# Did it work for someone with your cards? Reports from readers' machines

- **What you find here:** every report a reader sent about their own machine: the cards, the board, what worked,
  what failed, and each number they measured. All of them are about
  [P2P](../glossary.md#p2p-peer-to-peer-peer-access): the cards send data straight to each other instead of through
  [system RAM](../glossary.md#system-ram).
- **In short:** fourteen machines with a full report so far, each now a file in [reports/](../../reports/README.md),
  which also has the shorter reports and those sent to the patch's original repository; they have a row in
  [compatibility.md](../compatibility.md#readers-machines-outside-reports) and in
  [boards.md](../boards.md#what-is-known-board-by-board). On every one, the copies that were checked arrived byte for
  byte once the machine was set up right. One machine, on an Intel desktop CPU, cannot have P2P at all: its CPU passes
  writes between the cards but not reads ([intel.md](../intel.md)). Not every pair was checked on every machine: each report says what was. What that bought depended on the program. llama.cpp with one model in
  [tensor split](../glossary.md#tensor-parallel-tensor-split-layer-split) gained most:
  [prompts](../glossary.md#prompt-processing-and-generation) 6 to 56 % faster and generation 8 to 18 % faster on
  four RTX 2080 Ti, prompts 7 % faster on an RTX 5070 Ti + RTX 5060 Ti. Layer split gained nothing, and vLLM and
  ComfyUI did not gain on the four RTX 2080 Ti. On four RTX 3090s vLLM went from 21 to 96 tokens per second for one
  user, but a new PCIe switch arrived together with P2P, and the two were not measured apart. On two RTX 5090s vLLM gave
  many users at once 21-24 % more tokens per second, and the first token came 13-21 % sooner. Three limits came up:
  cards on two CPU sockets (no P2P, or P2P about 25 times slower than through system RAM), a card on a narrow x4
  link, and copies that came back wrong without any error until
  [`iommu=pt`](../glossary.md#iommu-passthrough-iommupt) was set, or on RTX 50 cards until two driver settings were.
- **Who it is for:** you, before you start: look for your cards or your board in the table below. And you again once
  you have a result, working or not: [add your report](../../reports/README.md#add-your-report).

Thank you to everyone who sent one. My own machines are in [setups.md](setups.md), and every machine tried so far
has a row in [compatibility.md](../compatibility.md). A word you do not know is in the [glossary](../glossary.md).

## Find a machine like yours

One row per report. Each report is a file in [reports/](../../reports/README.md), the folder with every machine
tried, mine and readers', named after its hardware; that folder's index also has the shorter reports.

| Cards | Board | Outcome | Reported |
|---|---|---|---|
| [Two RTX 3090s](../../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md), 256 MB memory window as found | Huananzhi X99-F8, Xeon E5-2690 v4; no Resizable BAR setting in the BIOS | **works**: both windows grown, every byte checked, 10.27 GB/s each way | [geforce-dynbar1-p2p#5](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/5), 2026-11-14 |
| [RTX 3080 Ti + RTX 3090](../../reports/xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink.md) | Huananzhi X99-QD3, Xeon E5-2696 v4; the RTX 3080 Ti on an OCuLink cable at PCIe 3.0 x4; Secure Boot on | **works with limits**: every byte checked; the x4 link sets the speed, and NCCL was slower with P2P for large messages | [geforce-dynbar1-p2p#4](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/4), 2026-11-11 |
| [Four RTX 2080 Ti](../../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md) | Intel X79, Xeon E5-2680 v2, one socket | **works**: every pair checked; llama.cpp in tensor split faster, vLLM and ComfyUI not | [issue 2](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/2) |
| [Five RTX 2080 Ti 22 GB](../../reports/4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md) | HP ProLiant DL580 Gen9, four sockets (4x Xeon E7-8890 v4) | **works with limits**: byte-exact, but between sockets slower than through system RAM | [issue 3](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/3) |
| [RTX 2070 + RTX 3060](../../reports/ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md), two generations (route 1) | ASUS TUF GAMING X570-PRO, Ryzen 7 5800X; the RTX 3060 in the chipset slot | **works**: 6.59 GB/s each way, the chipset slot's limit; needed `iommu=pt` | [#6](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/6), 2026-11-28 |
| [Four Tesla P40s](../../reports/2x-xeon_x99_4x-tesla-p40.md) | dual-socket Intel X99, two cards on each socket; NVIDIA's stock driver, no patch | **works with limits**: inside each socket's pair, and only with `iommu=pt`; not across the sockets | [issue 1](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/1) |
| [Four RTX 3090s](../../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md), behind a PCIe switch | ASRock X470 Taichi Ultimate, Ryzen 9 3950X; a Broadcom PEX88096 PCIe 4.0 switch card in the CPU slot | **works**: all six pairs, 26.36 GB/s each way, three pairs checked byte for byte; vLLM 21 -> 96 tokens/s for one user, with the switch and P2P arriving together | [#7](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/7), 2026-12-02 |
| [RTX 5070 Ti + RTX 5060 Ti 16 GB](../../reports/ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md), two different RTX 50 chips | ASUS ProArt B850-CREATOR, Ryzen 5 9600X; NVIDIA's own driver 620.85.02, no patch | **works**: every copy checked with `p2p_patterns` once three settings were in, 18-21 GB/s; llama.cpp prompts 7 % faster, generation the same | [#8](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/8), 2026-12-03 |
| [Three RTX 3090s](../../reports/epyc-7302_supermicro-h12ssl-i_3x-rtx3090.md), every card at x16 on CPU lanes | Supermicro H12SSL-i, EPYC 7302, one socket | **works**: every byte checked on all three pairs, 26.4 GB/s each way; llama.cpp in tensor split generates 69 % faster than layer split, at the same prompt speed | [geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1) |
| [RTX 3060 + RTX 3090](../../reports/core-i9-10900kf_alienware-0n43jm_rtx3060_rtx3090.md), both in CPU slots | Alienware, Intel Core i9-10900KF; this guide's patched driver 620.73.04 | **does not work, on any driver**: the CPU passes writes between its slots, not reads; the driver refuses the pair, as designed. VRAMShare works there | [issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10), 2026-12-14/15 |
| [Two RTX 5090s](../../reports/threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md), 32 GB each | ASUS Pro WS TRX50-SAGE WIFI, Threadripper 9960X; NVIDIA's own driver 615.71.09, no patch; Secure Boot on | **works**: every copy checked with `p2p_patterns`, 25-28 GB/s; vLLM 21-24 % more tokens/s for many users at once, first token 13-21 % sooner | [issue 11](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/11), 2026-12-15 |
| [Four RTX 3060s](../../reports/ryzen5-9600_asus-prime-b650-plus_3x-rtx3060-ga106-pex8749_rtx3060-ga104-pex8749.md), three GA106 and one GA104 | ASUS PRIME B650-PLUS, Ryzen 5 9600; all four behind a PEX8749 PCIe 3.0 switch card | **works with limits**: the three GA106 pairs passed the integrity test at 6.59 GB/s each way; CUDA refused the GA104 with the others (the shim not tried) | [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3), 2026-12-06 |
| [Two RTX 3060s](../../reports/ryzen5-3600_msi-b550-a-pro_rtx3060-ga104_rtx3060-ga104-chipset.md), both GA104 | MSI B550-A PRO, Ryzen 5 3600; one card in the chipset slot | **works**: integrity test passed, at the chipset slot's 3 GB/s; HyperQwen +20 % with 96 clients | [geforce-dynbar1-p2p#5](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/5), 2026-12-14 |
| [Three RTX 3060s](../../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md), one GA106 and two GA104, with the chip shim | Gigabyte X570 UD, Ryzen 5 3600; two cards behind the chipset | **works**: integrity test passed on every pair, the two chipset cards included; NCCL 22 % faster at 16 MiB with the shim and `NCCL_P2P_LEVEL=PHB`; a 35B vision model ran across all three | [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7739457931), 2026-12-15 and 12-16 |
| [Three RTX 3060s](../../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_2x-rtx3060-ga104-chipset.md), all GA104, the same machine after a swap | Gigabyte X570 UD, Ryzen 5 3600; two cards behind the chipset | **works** without the shim: the two chipset cards passed the integrity test; llama.cpp prompts 14 % faster than through system RAM, generation 4 %, and 7 % more with VRAMShare's NCCL fork | [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7817054173), 2026-12-16 to 12-18 |

## Add your report

How to send one, and what to include: [reports/README.md](../../reports/README.md#add-your-report). Your machine gets a
file in [reports/](../../reports/README.md), a row in the table at the top, and a row in
[compatibility.md](../compatibility.md).

## Moved from this page

Each report now has a file of its own in [reports/](../../reports/README.md), named after its hardware.

| Section | Now |
|---|---|
| <a id="outside-reports-rtx-30-pairs-on-two-huananzhi-x99-boards"></a><a id="outside-report-two-rtx-3090s-on-a-huananzhi-x99-f8"></a><a id="two-rtx-3090s-on-a-huananzhi-x99-f8-no-resizable-bar-setting-in-the-bios-works"></a>Two RTX 3090s on a Huananzhi X99-F8, no Resizable BAR setting in the BIOS (works) | [xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md](../../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md) |
| <a id="outside-report-rtx-3080-ti--rtx-3090-on-a-huananzhi-x99-qd3"></a><a id="rtx-3080-ti--rtx-3090-on-a-huananzhi-x99-qd3-one-card-on-an-oculink-cable-works-with-limits"></a>RTX 3080 Ti + RTX 3090 on a Huananzhi X99-QD3, one card on an OCuLink cable (works with limits) | [xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink.md](../../reports/xeon-e5-2696v4_huananzhi-x99-qd3_rtx3090_rtx3080ti-oculink.md) |
| <a id="outside-report-four-rtx-2080-ti-on-an-x79-board"></a><a id="four-rtx-2080-ti-on-an-intel-x79-board-works"></a>Four RTX 2080 Ti on an Intel X79 board (works) | [xeon-e5-2680v2_x79_4x-rtx2080ti.md](../../reports/xeon-e5-2680v2_x79_4x-rtx2080ti.md) |
| <a id="outside-report-five-rtx-2080-ti-22-gb-on-a-four-socket-server"></a><a id="five-rtx-2080-ti-22-gb-in-a-four-socket-hp-proliant-dl580-works-with-limits"></a>Five RTX 2080 Ti 22 GB in a four-socket HP ProLiant DL580 (works with limits) | [4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md](../../reports/4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md) |
| <a id="outside-report-rtx-2070--rtx-3060-on-an-x570"></a><a id="rtx-2070--rtx-3060-on-an-asus-x570-board-two-generations-works"></a>RTX 2070 + RTX 3060 on an ASUS X570 board, two generations (works) | [ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md](../../reports/ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md) |
| <a id="outside-report-four-tesla-p40s-on-a-dual-socket-x99"></a><a id="four-tesla-p40s-on-a-dual-socket-x99-nvidias-stock-driver-works-with-limits"></a>Four Tesla P40s on a dual-socket X99, NVIDIA's stock driver (works with limits) | [2x-xeon_x99_4x-tesla-p40.md](../../reports/2x-xeon_x99_4x-tesla-p40.md) |
| <a id="outside-report-four-rtx-3090s-behind-a-pex88096-switch-on-an-x470"></a><a id="four-rtx-3090s-behind-a-pex88096-pcie-switch-on-an-asrock-x470-works"></a>Four RTX 3090s behind a PEX88096 PCIe switch on an ASRock X470 (works) | [ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md](../../reports/ryzen9-3950x_asrock-x470-taichi-ultimate_4x-rtx3090-pex88096.md) |
| <a id="outside-report-rtx-5070-ti--rtx-5060-ti-16-gb-on-an-asus-b850"></a><a id="rtx-5070-ti--rtx-5060-ti-16-gb-on-an-asus-b850-board-two-different-rtx-50-chips-works"></a>RTX 5070 Ti + RTX 5060 Ti 16 GB on an ASUS B850 board, two different RTX 50 chips (works) | [ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md](../../reports/ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md) |
| <a id="outside-report-three-rtx-3090s-on-a-supermicro-h12ssl-i-epyc-7302"></a><a id="three-rtx-3090s-on-a-supermicro-h12ssl-i-epyc-7302-every-card-at-x16-on-cpu-lanes-works"></a>Three RTX 3090s on a Supermicro H12SSL-i, EPYC 7302, every card at x16 on CPU lanes (works) | [epyc-7302_supermicro-h12ssl-i_3x-rtx3090.md](../../reports/epyc-7302_supermicro-h12ssl-i_3x-rtx3090.md) |
| <a id="outside-report-rtx-3060--rtx-3090-on-an-intel-core-i9-10900kf"></a><a id="rtx-3060--rtx-3090-on-an-intel-core-i9-10900kf-both-in-cpu-slots-does-not-work"></a>RTX 3060 + RTX 3090 on an Intel Core i9-10900KF, both in CPU slots (does not work) | [core-i9-10900kf_alienware-0n43jm_rtx3060_rtx3090.md](../../reports/core-i9-10900kf_alienware-0n43jm_rtx3060_rtx3090.md) |
| <a id="outside-report-two-rtx-5090s-on-an-asus-pro-ws-trx50-sage-wifi"></a><a id="two-rtx-5090s-on-an-asus-pro-ws-trx50-sage-wifi-nvidias-own-driver-works"></a>Two RTX 5090s on an ASUS Pro WS TRX50-SAGE WIFI, NVIDIA's own driver (works) | [threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md](../../reports/threadripper-9960x_asus-pro-ws-trx50-sage-wifi_2x-rtx5090.md) |
| <a id="outside-report-four-rtx-3060s-behind-a-pex8749-switch-on-an-asus-b650"></a><a id="four-rtx-3060s-behind-a-pex8749-switch-on-an-asus-b650-three-of-one-chip-works-with-limits"></a>Four RTX 3060s behind a PEX8749 switch on an ASUS B650, three of one chip (works with limits) | [ryzen5-9600_asus-prime-b650-plus_3x-rtx3060-ga106-pex8749_rtx3060-ga104-pex8749.md](../../reports/ryzen5-9600_asus-prime-b650-plus_3x-rtx3060-ga106-pex8749_rtx3060-ga104-pex8749.md) |
| <a id="outside-report-two-rtx-3060s-ga104-on-an-msi-b550-a-pro"></a><a id="two-rtx-3060s-ga104-on-an-msi-b550-a-pro-one-in-the-chipset-slot-works"></a>Two RTX 3060s (GA104) on an MSI B550-A PRO, one in the chipset slot (works) | [ryzen5-3600_msi-b550-a-pro_rtx3060-ga104_rtx3060-ga104-chipset.md](../../reports/ryzen5-3600_msi-b550-a-pro_rtx3060-ga104_rtx3060-ga104-chipset.md) |
| <a id="outside-report-three-rtx-3060s-two-chips-on-a-gigabyte-x570-ud"></a><a id="three-rtx-3060s-two-different-chips-on-a-gigabyte-x570-ud-with-the-chip-shim-works"></a>Three RTX 3060s, two different chips, on a Gigabyte X570 UD, with the chip shim (works) | [ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md](../../reports/ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md) |
