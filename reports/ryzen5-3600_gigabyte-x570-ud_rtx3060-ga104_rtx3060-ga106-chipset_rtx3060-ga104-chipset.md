<a id="outside-report-three-rtx-3060s-two-chips-on-a-gigabyte-x570-ud"></a>
# Three RTX 3060s, two different chips, on a Gigabyte X570 UD, with the chip shim (works)

**In short:** an RTX 3060 on the GA106 chip and two on the GA104 got P2P on every pair, with this guide's chip-ID
[shim](../docs/glossary.md#the-shim-the-patched-copy-of-libcuda) for CUDA. Every pair passed the integrity test, both
mixed pairs included. Two of the cards sit behind the X570's chipset, and that pair passed as well: on the Intel Z390
and the AMD B550 tried before, two cards behind one chipset got nothing through. NCCL needed the shim and
`NCCL_P2P_LEVEL=PHB` together to use P2P between all three cards; a 16 MiB all-reduce then took 22 % less time. A
35B vision model then ran split across all three cards, over P2P.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 5 3600 |
| Board | Gigabyte X570 UD (AMD X570) |
| Cards | 3x RTX 3060 12 GB: GPU 0 GA106 (`10de:2504`) and GPU 1 GA104 (`10de:2487`) in chipset slots at PCIe 4.0 x4, GPU 2 GA104 in the CPU slot at PCIe 4.0 x16; BAR1 16 GiB each |
| Switches, splitters, cables | none |
| Machine | Gigabyte X570 UD, Ryzen 5 3600 |
| Software | Gentoo, kernel 7.3.8; this guide's patched driver 620.73.04 (the fork at `cfcccdc`), per card `RMDynBar1P2PEnable=1`; CUDA 13.0; `iommu=pt`; the shim with `P2P_CHIP_IMPL_MAP=0x170:0x6:0x4` |
| Who, when | [EmilienIT](https://github.com/EmilienIT), [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7739457931), 2026-12-15, trying the shim at my suggestion; the model and the second chipset pair 2026-12-16 ([follow-up](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7787582208)); not reproduced here |

**Result:**

- **CUDA:** without the shim it paired only the two GA104 cards (2 of 6 directions). The shim reports the GA106
  (implementation `0x6`) as a GA104 (`0x4`) under Ampere (architecture `0x170`): 6 of 6.
- **Integrity test** (the fork's `p2p-integrity` binary, 4 GiB at most): 264 of 264 cases, 1,403.6 GiB byte-exact both
  ways, on all three pairs. The driver's refusal and BAR1 gate counters stayed at 0, and so did the PCIe error
  counters. The kernel log was not checked.

| Pair | Chips | Slots | One way | Both ways at once |
|---|---|---|---:|---:|
| GPU 0 + GPU 1 | GA106 + GA104 | both behind the chipset | 6.45 GB/s | 6.45 GB/s in all |
| GPU 0 + GPU 2 | GA106 + GA104 | chipset + CPU | 6.59 GB/s | 12.73 GB/s in all |
| GPU 1 + GPU 2 | GA104 + GA104 | chipset + CPU | 6.59 GB/s | 12.73 GB/s in all |

**NCCL** 2.30.7 from PyTorch 2.14, three processes, a BF16 all-reduce, the medians of three launches:

| Shim | `NCCL_P2P_LEVEL` | Route between the cards | 2 MiB | 16 MiB | 64 MiB |
|---|---|---|---:|---:|---:|
| off | default | system RAM | 1.26 ms | 9.71 ms | 38.5 ms |
| off | `PHB` | P2P on one of the three links | 1.25 ms | 9.66 ms | 38.3 ms |
| on | default | P2P on one of the three links | 1.16 ms | 9.29 ms | 36.8 ms |
| **on** | **`PHB`** | **P2P on all three** | **1.00 ms** | **7.59 ms** | **30.3 ms** |

- The shim alone put the GA106 + GA104 link on P2P, `PHB` alone the link through the CPU; only both did all three.
  Every result was checked on every card. The shim was loaded into each process.
- **A model across all three cards:** HyperQwen (vLLM) with Qwen4-35B-A3B Vision split in three stages (pipeline
  parallel), four requests at once, NCCL on P2P: 231 tokens/s out, 379 with the reader's own change for MTP drafting
  in this layout. Two of the GA104 cards alone in tensor parallel did 281, and 394-397 with drafting: for this
  model, which fits on two cards, the third card added no speed. The reader's numbers:
  [syv-ai/HyperQwen#575](https://github.com/syv-ai/HyperQwen/issues/575#issuecomment-7745697087).
- **The two chipset cards again, both GA104:** later the reader swapped the GA106 for a third GA104, in the same
  chipset slot. That pair passed the integrity test without the shim, 264 of 264 cases, 6.45 GB/s each way. That
  layout has [its own report](ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_2x-rtx3060-ga104-chipset.md), with llama.cpp over P2P against system RAM.

**Not tested:** the model without the shim (the GA106 was gone by then), so what P2P bought there is not measured;
training; the kernel log during the runs.

## Memory sharing on the same chipset pair (2026-12-17)

With GPU 0 swapped for a GA104, the two cards behind the chipset also passed VRAMShare's copy test both ways (copies
into the other card 6.45 GB/s, reads 2.0 GB/s, every word right), so this X570's chipset carries traffic between two
of its own slots by either route. On an AMD B550 and an Intel Z390 two cards behind one chipset got nothing through.
Details: [VRAMShare's report](https://github.com/Cinderella-Man/vramshare/blob/main/reports/ryzen5-3600_gigabyte-x570-ud_2x-rtx3060-ga104-chipset.md).
