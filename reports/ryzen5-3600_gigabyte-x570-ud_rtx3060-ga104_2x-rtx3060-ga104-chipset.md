# Three RTX 3060s (GA104), two behind the chipset of a Gigabyte X570 UD (works)

**In short:** two RTX 3060s, both in slots behind the board's AMD X570 chipset, have P2P without any shim, and a
model split across them gains from it. llama.cpp read prompts 14 % faster than through system RAM and generated 4 %
faster. VRAMShare's NCCL fork, swapped in with nothing set, kept P2P and generated another 7 % faster, with 4 % less
GPU energy per token. On an AMD B550 and an Intel Z390, two cards behind one chipset got nothing through.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 5 3600 |
| Board | Gigabyte X570 UD (AMD X570) |
| Cards | 3x RTX 3060 12 GB, all GA104 (`10de:2487`): GPU 0 and GPU 1 behind the X570 chipset at PCIe 4.0 x4, GPU 2 in the CPU slot at PCIe 4.0 x16; BAR1 16 GiB each; power limit 170 W per card |
| Switches, splitters, cables | none |
| Software | Gentoo, kernel 7.3.8; this guide's patched driver 620.73.04 (the fork at `cfcccdc`), per card `RMDynBar1P2PEnable=1`; `iommu=pt`; no chip shim (all three cards are one chip); llama.cpp built with NCCL (the llama.cpp-vramshare build at `3d64e2f`); NVIDIA's NCCL 2.32.7 and VRAMShare's NCCL fork, release `.7` (`78f9a01`) |
| Who, when | [EmilienIT](https://github.com/EmilienIT), geforce-dynbar1-p2p#3: [the integrity test](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7787582208) 2026-12-16, [llama.cpp](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7817054173) 2026-12-17, [the fork as it comes](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7840312112) 2026-12-18; not reproduced here |

The same machine with a GA106 in GPU 0's slot, before this layout:
[its report](ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md).

**Result:**

- **Integrity test** on the two chipset cards, without the shim: 264 of 264 cases, 6.45 GB/s each way, each direction
  measured on its own.
- **llama.cpp across the two chipset cards:** Qwen3.6-35B-A3B Q4_K_M split across both in tensor split, ten
  repetitions per row after a warm-up. The first three rows are one session. The last two are a later one, after a
  reboot, with NVIDIA's NCCL over P2P measured again.

| NCCL 2.32.7 | Route between the cards, from NCCL's log | Prompts, 2,048 tokens (tokens/s) | Generation, 128 tokens (tokens/s) | GPU energy per 1,000 generated tokens |
|---|---|---:|---:|---:|
| NVIDIA's, `NCCL_P2P_DISABLE=1` | system RAM | 2,137.39 | 101.25 | 0.660 Wh |
| NVIDIA's | P2P | 2,442.61 | 104.99 | 0.646 Wh |
| VRAMShare's fork, P2P off, memory sharing set by hand | VRAMShare | 2,441.70 | 111.70 | 0.637 Wh |
| *later session:* NVIDIA's | P2P | 2,444.48 | 104.65 | 0.629 Wh |
| **VRAMShare's fork, nothing set** | **P2P, chosen by the fork** | **2,459.57** | **111.81** | **0.601 Wh** |

- **P2P against system RAM:** prompts +14.3 %, generation +3.7 %.
- **The NCCL fork with nothing set** chose P2P on its own. Against NVIDIA's NCCL over P2P in the same session:
  generation +6.8 %, prompts +0.6 %, GPU energy per generated token -4.5 %. Its slowest generation repetition
  (110.41 tokens/s) beat NVIDIA's fastest (104.83). It set up 8 channels between the two cards; NVIDIA's NCCL set up 2.
- **Where the gain comes from:** the fork's own kernels for small all-reduces
  ([procedure step 15](../docs/procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p)), the only kind generation
  sends. Memory sharing set by hand came out within 0.1 % of it. So on a pair with P2P, swapping in the fork is all
  it takes; VRAMShare is for pairs without P2P
  ([VRAMShare's report on this pair](https://github.com/Cinderella-Man/vramshare/blob/main/reports/ryzen5-3600_gigabyte-x570-ud_2x-rtx3060-ga104-chipset.md)).
- **Checks:** the reader checked each process's NCCL library and NCCL's connection log on every row. With the fork as
  it comes, three greedy answers matched the earlier token IDs and FP32 logits bit for bit. Energy covers the two
  cards during the measured repetitions only. One launch per row; in the later session the fork ran first, on cooler
  cards.
- The command:
  `llama-bench -ngl 99 -sm tensor -ts 1/1 -fa on -b 2048 -ub 512 -t 6 -p 2048 -n 128 -r 10 -o jsonl --progress -v`.
- **vLLM across all three cards**, in the reader's own experimental build (HyperQwen with Qwen4-35B-A3B, tensor and
  expert parallel over three cards): NVIDIA's NCCL over P2P gave 383.8 tokens/s over the whole run, VRAMShare's fork
  with memory sharing set by hand 442.8 (+15.4 %). The fork as it comes was not run there, so how much of that the fork
  gives over P2P alone is not measured. Details:
  [VRAMShare's report](https://github.com/Cinderella-Man/vramshare/blob/main/reports/ryzen5-3600_gigabyte-x570-ud_2x-rtx3060-ga104-chipset.md#llamacpp-and-vllm-through-the-nccl-fork).

**On the way:** nothing went wrong that the reader reported.

**Not tested:** llama.cpp on pairs with the CPU-slot card; generation deep into a long chat (it was measured from an
empty context); a chat through llama-server; vLLM with the fork as it comes; training; the kernel log during the
llama.cpp runs.
