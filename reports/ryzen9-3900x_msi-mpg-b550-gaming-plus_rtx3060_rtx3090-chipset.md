<a id="rtx-3060--rtx-3090"></a>
# RTX 3060 + RTX 3090, two different RTX 30 chips, the RTX 3090 in a chipset slot (works)

**In short:** an RTX 3060 and an RTX 3090 are both RTX 30 cards, but on two different chips (GA106 and GA102), and CUDA
does not pair two different chips by itself. With the RTX 3060's opt-in and the [chip
shim](../docs/procedure.md#t5-cuda-and-the-integrity-test), CUDA paired them, the [integrity
test](../docs/glossary.md#integrity-test) found every byte right, and every program I ran used P2P: NCCL, PyTorch,
llama.cpp, vLLM and Strata. An AI agent with only this repository then set it up for every boot, and it held through two
reboots. On this board the RTX 3090 sits in the slow chipset slot, so the gains are modest: llama.cpp read prompts 3 to
4 % faster at the split by memory (`-ts 2/1`) and about 20 % faster with the RTX 3090 taking three quarters
(`-ts 3/1`), the best split for chat; at the even split P2P was 9 % slower ([which split for which
job](#which-split-for-which-job)). vLLM served 32 chats at once 3 % faster. vLLM's own all-reduce made those 32 chats
17 % slower than NCCL over P2P: leave it off on a board like this. Blender's "Distribute memory across devices" appears
with the shim and splits a scene between the cards, but rendered 65 times slower than the RTX 3090 alone.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 9 3900X |
| Board | MSI MPG B550 GAMING PLUS (AMD B550) |
| Cards | RTX 3060 12 GB (GA106) in the CPU slot, PCIe 4.0 x16, 16 GiB memory window; RTX 3090 24 GB (GA102) in the B550 board's chipset slot, PCIe 3.0 x4, 32 GiB memory window |
| Switches, splitters, cables | none |
| Machine | the test rig: a B550 board, Ryzen 9 3900X, 32 GB of RAM |
| Software | this guide's patched driver at `cfcccdc` on Ubuntu's `nvidia-driver-620-open` 620.73.04, trial load with `P2P_ENABLE=1` (the RTX 3060's opt-in), then on 2026-12-18 the boot install with the opt-in written by `p2p-enable.sh`; the chip shim with `P2P_CHIP_IMPL_MAP=0x170:0x6:0x2`; NCCL 2.32.6 and llama.cpp `ce8635e` (built with NCCL) on CUDA 13.5; PyTorch 2.14.0 and vLLM 0.34.0 with their NCCL 2.30.7; Strata's Qwen3.6 engine from the `nccl` branch at `74f8161` |
| Who, when | my test rig, 2026-12-17; the boot install on 2026-12-18, set up by an AI agent, then a second reboot, the integrity test on it, llama.cpp's splits and Blender |

**Result: the data exchange.** NVIDIA's stock driver against the patched driver with the shim. P2P is capped by the
chipset slot's link, as on every pair in these slots:

| | NVIDIA's stock driver (no P2P) | Patched driver and the shim (P2P) |
|---|---|---|
| CUDA peer access | refused | granted both ways (refused without the shim: the driver says `OK`, CUDA says no) |
| Copy one way, RTX 3090 -> RTX 3060 / RTX 3060 -> RTX 3090 | 2.69 / 2.48 GB/s | 3.28 / 2.93 GB/s |
| Both ways at once | 3.41 GB/s | **5.50 GB/s** |
| Start of a copy (latency) | 18 / 20 µs | **1.8 / 1.0 µs** |
| NCCL all-reduce, 1 GiB (`nccl-tests`) | 1.84-1.89 GB/s | **2.73-2.74 GB/s** (+46 %) |
| Integrity test, both directions, `cudaMalloc` and `cuMem`, 4 KiB to 4 GiB | | **PASS**: 264 cases, 1.4 TiB byte-exact, 10.5 minutes, no `Xid`, `AER` or IOMMU lines |

`p2pBandwidthLatencyTest` and `nvbandwidth` gave the same copy speeds. A kernel on the RTX 3060 reading the RTX 3090's
memory across the chipset is slow: 0.9 to 1.1 GB/s, against 2.8 GB/s the other way.

**Result: the programs.** Every P2P run's own log showed the route (`via P2P/direct pointer` in one process,
`via P2P/CUMEM` for PyTorch's and vLLM's one process per card), and every run without the shim `via SHM`, through
system RAM. Both arms ran on the same driver in the same boot, in turns, each twice, the second round in reverse
order.

llama.cpp, one model across both cards with tensor split (`-sm tensor -ts 2/1`, the RTX 3090 first), tokens per
second, median of ten repetitions (five for the last two models):

| Model | Prompt, 2048 tokens: RAM -> P2P | Generation: RAM -> P2P |
|---|---|---|
| Qwen3.8-27B UD-Q5_K_S (18.8 GB) | 841 -> **871** (+3.6 %) | 39.7 -> **40.5** (+2.1 %) |
| Qwen3.6-35B-A3B Q4_K_M (20.4 GB) | 2,617 -> **2,723** (+4.1 %) | 122.1 -> **125.5** (+2.8 %) |
| Qwen3.8-27B Q8_0 (29 GB: fits only on both cards) | 869 -> **898** (+3.4 %) | 29.2 -> 29.4 (+0.7 %) |

- 512-token prompts gained the same: +3.9, +4.2 and +2.6 %.
- llama.cpp's default layer split gained nothing: 1,586 tokens/s prompt and 28.2 generation, with or without P2P.
  On this pair it read prompts faster than tensor split (1,586 against 871), and generated 30 % slower.
- `llama-server` over P2P with a `q8_0` cache answered three chat requests word for word as it did without P2P.

vLLM, Qwen3-8B (bf16) with tensor parallel 2, its own all-reduce off (`--disable-custom-all-reduce`) unless named:

| | Through system RAM | NCCL over P2P | vLLM's own all-reduce, over P2P |
|---|---|---|---|
| A 4,096-token prompt, seconds to the first token | 2.28 | **2.19** (3.8 % less) | 2.17 |
| One chat, tokens/s | 39.3 | 39.4 | 39.1 |
| 8 chats at once, tokens/s | 155 | **158** (+1.8 %) | 154 |
| 32 chats at once, tokens/s | 509 | **524** (+3.0 %) | 437 (**-14 %**) |

vLLM's own all-reduce is the kernel that reset this board on two other pairs. Here the
[pattern test](../docs/troubleshooting.md#the-machine-resets-data-fabric-sync-flood) passed (`DATA OK` at 36 x 512 for
30 seconds) and vLLM ran clean with it, twice. It was slower, though: its kernels read the other card's memory, and
reads across this chipset link are slow.

PyTorch (two processes, the shim in each): all-reduce 2.72 against 1.84 GB/s, every result right.

Strata, Qwen3.6-35B-A3B with its second-card expert tier (`--peer-device`: the RTX 3060 runs the model, the RTX 3090
holds the experts the RTX 3060 has no room for). Its log said `P2P yes` with the shim and `P2P no` without it. Both
read prompts at about 98 tokens/s and generated about 42.5 tokens/s, with the same tokens: this tier sends its
results back through system RAM either way. The RTX 3060 alone was faster (577 / 49.5), the RTX 3090 alone, which
holds the whole model, much faster (1,363 / 136). Strata's split engine, the part that uses NCCL and P2P, needs two
cards of the same model and did not run on this pair.

**On the way:**

- Without the shim CUDA refused the pair while `nvidia-smi topo -p2p r` said `OK` (step T5). The shim's map comes
  from its own output: implementation `0x6` for the GA106 and `0x2` for the GA102.
- This machine also had Ubuntu's older CUDA 12.4 (`nvidia-cuda-toolkit`). llama.cpp's and Strata's builds took its
  libraries, and vLLM's first start failed with it
  ([troubleshooting](../docs/troubleshooting.md#a-build-or-vllms-first-start-picks-ubuntus-older-cuda-124)).

**2026-12-18: at every boot, set up by an AI agent.** An AI agent with only this repository, told to follow
[SETUP-WITH-AI.md](../SETUP-WITH-AI.md), took this machine from NVIDIA's closed driver 580.178.04 (its packages
held) to P2P at every boot, with me as the owner (the BIOS, the reboots, the yes to each change). It was an installed
machine, not a fresh install: steps 1, 4 and 4b were done already, and step 2 was skipped on my word.

- Step 3 from the held 580: release the holds, then one `apt install` that put the 620 packages in and took the 580
  ones out (21 out, 21 in), the way [step 3](../docs/procedure.md#coming-from-another-driver-branch-580-595-) now
  describes. The stock 620.73.04 came up after the reboot.
- The trial load with the RTX 3060's opt-in and the shim (`P2P_CHIP_IMPL_MAP=0x170:0x6:0x2`): the integrity test
  `ALL PASS`, 264 cases, 1.4 TiB byte-exact, 3.28 / 2.92 GB/s one way and 5.47 GB/s both ways at once, in 10.5
  minutes, with no `Xid`, `AER` or IOMMU lines.
- The RTX 3060's opt-in for every boot (`p2p-enable.sh --yes` for its address), udev and `nvidia-persistenced` back to
  Ubuntu's defaults, the boot install, one reboot. After it `p2p-check.sh` ended in `SETUP OK, DATA NOT CHECKED`, the
  RTX 3060 showed `RMDynBar1P2PEnable running '1' next load '1'`, the driver had loaded once from the patched build,
  `nvidia-smi topo -p2p r` showed `OK`, `p2p_access` printed `YES` both ways with the shim, and the desktop and
  `nvidia-persistenced` ran on the patched driver.

On the way, the agent stopped or guessed in 27 places. The ones that cost the most, all answered in the pages now: the
guide had no way from a held driver of another branch to 620, and step 17's line that releases held packages found none
of them (`dpkg -l` marks them `hi`, not `ii`); the shim's box spoke of Turing and RTX 50 cards only; step 15's checks
could not pass as written for a pair that needs the shim; step 16 named `p2p-enable.sh` only in the Turing box, so its
place in the order for an RTX 30 card that is not GA102 was left to guess; under `sudo` the integrity test was built
with Ubuntu's older CUDA 12.4
([troubleshooting](../docs/troubleshooting.md#a-build-or-vllms-first-start-picks-ubuntus-older-cuda-124)). The RTX 3090
also came up at x2 instead of x4 after the cards had been moved; a reseat gave x4 again, and the speeds above are at x4
([troubleshooting](../docs/troubleshooting.md#one-pair-runs-at-half-the-speed-of-the-others)).

**2026-12-18, later: a second reboot, and the data check on the boot install.** After a second reboot the RTX 3060 still
showed `RMDynBar1P2PEnable running '1' next load '1'`, `p2p-check.sh` said `SETUP OK`, and the driver had loaded once
from the patched build. The integrity test then ran on the installed driver, through the shim: `ALL PASS`, 264 cases,
1.4 TiB byte-exact, 3.28 / 2.98 GB/s one way and 5.54 GB/s both ways at once, with no `Xid`, `AER` or IOMMU lines. [Step
18](../docs/procedure.md#18-back-to-stock) took the boot install out afterwards, and NVIDIA's closed 580.178.04 came
back with its packages held as before.

<a id="which-split-for-which-job"></a>
**2026-12-18: llama.cpp, which split for which job.** Every split and ratio on this pair, the patched driver at every
boot, llama.cpp `ce8635e` built with NCCL 2.32.6, both cards at their own power limits (350 / 170 W). llama-bench,
median of ten repetitions, tokens per second. Every tensor-split run's own NCCL log showed its route: `via P2P/direct
pointer` with the shim, `via SHM/direct` without it. Layer split moves almost nothing between the cards and uses no
NCCL, so it has one row per ratio.

Qwen3.8-27B UD-Q5_K_S (18.8 GB, fits the RTX 3090 alone):

| Split, ratio (RTX 3090 first) | Prompt 2048 | Prompt 16384 | Generation |
|---|---:|---:|---:|
| RTX 3090 alone | 1,518 | 1,388 | 41.8 |
| layer, 1/1 | 1,136 | 1,132 | 24.4 |
| layer, 2/1 | 1,583 | 1,734 | 28.2 |
| layer, 5/2 | 1,669 | **1,811** | 29.8 |
| layer, 3/1 | 1,650 | 1,749 | 30.7 |
| tensor, 1/1: through system RAM / P2P | 779 / 710 | 745 / 680 | 29.9 / 30.3 |
| tensor, 2/1: RAM / P2P | 840 / 871 | 810 / 839 | 39.7 / 40.5 |
| tensor, 5/2: RAM / P2P | 829 / 906 | 799 / 869 | 41.2 / 42.9 |
| tensor, 3/1: RAM / P2P | 813 / 977 | 793 / 952 | 40.8 / **43.8** |
| tensor, 4/1: RAM / P2P | 785 / 980 | 761 / 945 | 38.9 / 41.6 |

Qwen3.8-27B Q8_0 (29 GB, fits only on both cards; the even split does not fit):

| Split, ratio | Prompt 2048 | Prompt 16384 | Generation |
|---|---:|---:|---:|
| layer, 2/1 | 1,810 | 1,967 | 19.7 |
| layer, 5/2 | 1,845 | **1,971** | 20.9 |
| layer, 3/1 | 1,820 | 1,907 | 21.6 |
| tensor, 2/1: RAM / P2P | 869 / 901 | 840 / 865 | 29.2 / 29.6 |
| tensor, 5/2: RAM / P2P | 849 / 961 | 818 / 921 | 31.7 / 32.7 |
| tensor, 3/1: RAM / P2P | 840 / 1,023 | 821 / 994 | 31.1 / **32.9** |

`llama-server` as a chat would run it (a `q8_0` cache, flash attention, a 16K context), one request of 7,714 tokens and
a 256-token answer, three times each:

| Model, setup | Prompt, tokens/s | Answer, tokens/s |
|---|---:|---:|
| Q5_K_S, RTX 3090 alone | 1,350 | 39.0 |
| Q5_K_S, layer 5/2 | 1,580 | 28.1 |
| Q5_K_S, tensor 3/1, RAM / P2P | 761 / 910 | 38.8 / **41.4** |
| Q8_0, layer 5/2 | **1,714** | 20.0 |
| Q8_0, tensor 3/1, RAM / P2P | 796 / 947 | 29.9 / **31.5** |

Every setup started the answer with the same words.

- Long prompts: layer split, llama.cpp's default, read them 1.7-1.8 times as fast as the best tensor split.
- Chat: tensor split with the RTX 3090 taking three quarters (`-ts 3/1`) answered 47-57 % faster than layer split.
  There P2P added 19-22 % to prompts and 5-7 % to answers.
- **The even split is the exception.** At `-ts 1/1` tensor split over P2P read prompts 9 % slower than through system
  RAM, in three runs each. `-sm tensor` splits evenly when `-ts` is not given. Why is not known yet.
- With a model that fits the RTX 3090 alone, the RTX 3090 alone answered 6 % slower than the best tensor split and read
  prompts faster than any tensor split. The second card bought long prompts (layer split) or those 6 %.
- `NCCL_P2P_READ_ENABLE=1` (`via P2P/direct pointer/read`) cost 40-45 % of prompt speed: the RTX 3090 behind the chipset
  reads slowly. `NCCL_P2P_USE_CUDA_MEMCPY=1` (`via P2P/CUMEM/CE`) hung at the first exchange
  ([troubleshooting](../docs/troubleshooting.md#nccl-hangs-at-the-first-exchange-with-nccl_p2p_use_cuda_memcpy1)).

<a id="blender-cycles-distribute-memory"></a>
**2026-12-18: Blender Cycles, "Distribute memory across devices".** Blender 5.3.1 shows this option only when CUDA
offers peer access between the cards. Without the shim it was hidden, and Cycles listed both cards without peer
memory. With the shim in front of Blender
(`P2P_CHIP_IMPL_MAP=0x170:0x6:0x2 LD_PRELOAD=.../libchipid-shim.so blender`) it appeared, for CUDA and OptiX alike. A
scene with 14 GB of textures, every one used by one material, 1920 x 1080, 128 samples, CUDA:

| Cards | Render time (Blender's own count) | Memory used, RTX 3090 / RTX 3060 |
|---|---:|---|
| RTX 3090 alone | 1.5 s | 16.0 / - GB |
| both, without the option (the RTX 3060 fills up and reads the rest from system RAM) | 1.8 s | 16.0 / 11.8 GB |
| **both, with the option** | **98 s** | **8.9 / 7.9 GB** |
| RTX 3060 alone (the rest from system RAM) | 9.2 s | - / 11.8 GB |

The option works: the scene was split between the cards instead of copied to each, and every render's image agreed with
the others to 1/255 in every pixel. On this pair it rendered 65 times slower than the RTX 3090 alone and 54 times slower
than both cards without the option, because each card read the other's textures across the chipset link, where reads are
slow. Leave it off when one card sits behind the chipset.

**Not tested:** the procedure on a fresh install with this pair; both cards on CPU lanes (this board has one CPU slot),
also for Blender's option; why tensor split at the even split is slower with P2P; a vLLM model larger than the 8 GB per
card that fits the RTX 3060; Strata's split engine.
