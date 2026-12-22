# Two RTX 3090s on an ASUS ROG STRIX X570-F GAMING, Ryzen 9 5950X (works)

**In short:** with one model split across both cards, vLLM generated 12-24 % faster per user. Long prompts
gained less, 2-8 %. Most of the gain on Qwen4 came with vLLM's own way of adding up the two cards' results.
With that switched off, eight users together got fewer tokens per second than on the stock driver.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 9 5950X, one socket |
| Board | ASUS ROG STRIX X570-F GAMING (AMD X570), BIOS 5044 |
| Cards | 2x Gigabyte RTX 3090 24 GB (GA102), each on its own CPU root port at PCIe 4.0 x8 under load. BAR1 32 GiB each from Resizable BAR |
| Switches, splitters, cables | no switch or NVLink bridge |
| Software | Ubuntu 24.04.5, kernel 7.0.0-44-generic, `iommu=pt`, Secure Boot off. Ubuntu's stock 620.73.04 against this guide's patched 620.73.04 at every boot (fork `35e997e0`), CUDA Toolkit 13.1, vLLM in Docker |
| Who, when | a reader, [geforce-dynbar1-p2p#6](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/6), 2026-12-20, not reproduced here |

**Result:** vLLM with tensor parallel 2, both cards capped at 250 W. One run per setting after a warm-up.
Generation is the median tokens per second per user, 800 tokens each, 1,200 for code. Both models used
speculative decoding, where a second model or a part of the same model guesses the next few tokens.

| Generation, tokens per second | Stock driver, P2P off | Patched driver, P2P on |
|---|---|---|
| Qwen4-35B-A3B, one user | 237 | 274 |
| Qwen4, one user writing code | 395 | 443 |
| Qwen4, four users | 165 | 186 |
| Qwen4, eight users | 118 | 134 |
| Muse Glimmer 1.5, one user | 74 | 92 |
| Glimmer, four users | 48 | 57 |
| Glimmer, eight users | 39 | 44 |

- **Qwen4** ran in HyperQwen with vLLM 0.35.0rc1 and its MTP head. At 117,000 and 226,000 prompt tokens,
  prompt speed went from 5,683 to 6,123 and from 5,387 to 5,796 tokens per second.
- **Glimmer** ran in vLLM 0.36.0rc1 nightly with a DFlash draft model and NVFP4 weights run as W4A16 (Marlin).
  At 29,000 and 217,000 prompt tokens the figures were 1,527 to 1,580 and 1,163 to 1,190.
  For both models the reader divided the prompt length by the time to the first token.

vLLM added `CUSTOM` beside `PYNCCL` when P2P came on. Here is what that changed on Qwen4.
The last column counts all tokens divided by the time the whole run took.

| Qwen4, tokens per second | One user | Four, each | Eight, each | Eight, total |
|---|---|---|---|---|
| Stock driver | 237 | 165 | 118 | 911 |
| Patched, `--disable-custom-all-reduce` | 241 | 170 | 119 | 813 |
| Patched, vLLM's own all-reduce on | 274 | 186 | 134 | 1,034 |
| Same with `NCCL_P2P_READ_ENABLE=1` | 279 | 187 | 142 | 1,090 |

**Did the answers match?** Both setups scored 38 out of 42 tasks. With greedy decoding, 5 of 20 prompts gave
different wording from the one stock run. The same five differed on the patched driver with vLLM's own
all-reduce off and NCCL forced through system RAM. Repeated P2P runs agreed on 18 or 19 of 20. The cause is unknown.

**On the way:** the cards already had large enough memory windows. The owner set `RMForceStaticBar1=0` per card
without installing geforce-bar1-resize. The [integrity test](../docs/glossary.md#integrity-test) passed after the
reboot, after 30 minutes serving requests and after a cold boot. Each run checked 1,403.6 GiB in 264 cases.
Copies ran at 13.20 GB/s each way, 16.72-16.88 GB/s both ways at once.

**Not tested:** a second stock run of the 20 prompts, the cards without the power cap or NCCL's separate benchmarks.
