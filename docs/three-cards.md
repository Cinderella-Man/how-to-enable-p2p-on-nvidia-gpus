<a id="three-or-more-cards-three-rtx-3090s"></a>
# Three or more cards: what three RTX 3090s gain, and what differs from two

- **What you get:** in llama.cpp, one model split across three RTX 3090s reads prompts at about 1,700 tokens per
  second instead of about 350, and generates at 54.7 instead of 32.5. Most of that comes from building llama.cpp with
  [NCCL](glossary.md#nccl), NVIDIA's library for moving data between cards: about 1,370 through system RAM, with no
  patched driver. That step is this large with three or more cards only: for exactly two, llama.cpp has an all-reduce
  of its own without NCCL. [P2P](glossary.md#p2p-peer-to-peer-peer-access), the cards sending straight to each other, adds
  24 % on prompts and 7 % in generation. Layer split, llama.cpp's default, does not use NCCL and gains nothing from
  that step. [The results](#results) also have the fastest settings and speculative decoding (generation +69 %).
- **Who it is for:** owners of three or more cards that run on the patched driver. Measured on three RTX 3090s in a
  consumer X570 board: one behind the chipset at PCIe 4.0 x4, two on CPU lanes at PCIe 4.0 x8. With two cards,
  [procedure.md](procedure.md) is all you need; the results here include two cards for comparison.
- **What you need first:** [procedure.md](procedure.md). Its commands already take every card. This page adds
  [what differs from two cards](#what-differs-from-two-cards), the results, and how this machine was set up, with
  two cards that have no Resizable BAR.

## What differs from two cards

1. **List every card.** `GPUS` in `contrib/config.sh` ([procedure step 11a](procedure.md#11a-scripts-which-cards-which-build))
   and the per-card line of [step 11b](procedure.md#11b-driver-dynamic-bar1-for-each-card-rmforcestaticbar10) take
   all three; the commands there already do that. The [integrity test](glossary.md#integrity-test), which compares
   every byte that crosses, then runs every pair, one after the other: three pairs, about 1.4 TiB of copies each.
2. **Every card needs a large BAR1, even one whose vBIOS has no Resizable BAR.** BAR1 is the
   [memory window](glossary.md#bar1-the-memory-window) through which the rest of the machine sees a card's video
   memory, and the vBIOS is the card's own firmware. See [below](#bar1-on-cards-without-resizable-bar).
3. **Peer access between all cards at once needs fork commit `b70b69c`** or later (the guide pins it). Before it, the
   patched driver let each card map only one card's BAR1 of all the other cards' memory together
   ([troubleshooting](troubleshooting.md#three-or-more-cards-cudamalloc-runs-out-of-memory-with-peer-access-between-all-of-them)).
   With two cards that limit never showed. Programs that turn on peer access for whole cards hit it: llama.cpp with
   `GGML_CUDA_P2P=1`, for example. [Checked here](../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md), old build against new.
4. **NCCL on AMD with three or more GPUs needs `NCCL_P2P_LEVEL=PHB` or `SYS`.** By default it goes through system RAM
   between cards that meet in the CPU, like on Intel
   ([troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).
   `SYS` checked on this machine ([below](#llamacpp-build-it-with-nccl)), `PHB` on a single-socket EPYC 7302 with
   three RTX 3090s (outside report, [geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1): the same speed as `SYS`).
   VRAMShare's NCCL fork from release `.7` on ([procedure step 15](procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p))
   needs no setting for this: it allows P2P up to the CPU by itself wherever the driver offers it. On three RTX 3090s
   (X570, one behind the chipset) llama.cpp's prompts 1,690-1,710 against 1,354-1,363 tokens/s without the setting,
   generation 63-64 against 56 (2026-12-15).
5. **`NCCL_P2P_READ_ENABLE=1`: on this machine, only for a job on its two CPU-lane cards.** Two readers who set it
   with every card on CPU lanes lost 15 % and 45 % on llama.cpp's prompts, so measure it on yours
   ([troubleshooting](troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)).
   It has each card read from the others instead of writing, for every pair of the job. Between this machine's two
   cards on
   [CPU lanes](glossary.md#cpu-slot-cpu-lanes-chipset-slot) that was faster (large
   [all-reduces](glossary.md#all-reduce) +19 %, vLLM prompts +6.6 %, training +6 %); with the card behind the chipset
   in the job, large all-reduces were 43 % slower. So on all three cards leave it off, and set it for a job on GPUs 1
   and 2 only
   ([troubleshooting](troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)).

## Results

### llama.cpp: build it with NCCL

Build llama.cpp with NCCL first: on three cards that step is bigger than P2P. The table shows one model in
[tensor split](glossary.md#tensor-parallel-tensor-split-layer-split) across the three cards, where every card works
on every layer. Tokens per second, 2048-token prompts / generation (each route's rounds within about 1 %):

| llama.cpp | Stock driver (no P2P) | Patched driver |
|---|---|---|
| built without NCCL | 348 / 32.5 | 349 / 32.4; with `GGML_CUDA_P2P=1`: 525 / 42.3 |
| built with NCCL 2.32.6 | **1,366 / 51.2** (NCCL `via SHM`) | 1,362 / 51.0 (still `via SHM`); with `NCCL_P2P_LEVEL=SYS`: **1,695 / 54.7** (`via P2P/direct`) |

`via SHM` is NCCL's log line for system RAM, `via P2P/direct` its line for P2P.

- **Build llama.cpp with NCCL.** Without it llama.cpp moves the partial results of three or more cards with generic
  copies, one after another (its own all-reduce is for exactly two cards). With NCCL the same cards read prompts
  about 4 times faster and generate 58 % faster, even through system RAM on the stock driver. llama.cpp's CMake looks for NCCL by default (`GGML_CUDA_NCCL=ON`), and
  when none is installed it builds without it, printing only
  `NCCL not found, performance for multiple CUDA GPUs will be suboptimal`. Install NCCL, or build it
  ([NVIDIA/nccl](https://github.com/NVIDIA/nccl), `make src.build`) and pass `-DNCCL_ROOT=<nccl>/build`, before
  configuring llama.cpp.
- **`GGML_CUDA_P2P=1` matters only without NCCL** (+51 % prompts, +30 % generation there); with NCCL it changes about
  1 %, and on the stock driver nothing (peer access refused).
- **With this driver NCCL still used system RAM** for the three-card ring: NCCL's own rule keeps three or more GPUs on
  an AMD CPU off P2P through the CPU ([troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).
  `NCCL_P2P_LEVEL=SYS` switched it to P2P: +24 % prompts, +7 % generation.
- **The answers are the same.** Perplexity, a score computed from the model's output, over 16 chunks: 6.3572 over P2P
  and over system RAM, identical chunk for chunk (6.3570 without NCCL: a different summation order).
  [Kernel log](glossary.md#kernel-log) clean.
- Two cards (the two on CPU lanes, `-ts 1/1`): llama.cpp's own two-card all-reduce through system RAM 1,668 / 42.8,
  NCCL through system RAM 1,729 / 42.3, NCCL with P2P (no variable needed for two cards) 1,818 / 42.1.

**How it was measured.** llama.cpp's CUDA backend (upstream `0ce7f21`, CUDA 13.5), tensor parallel over the three
cards (`-sm tensor -ts 1/1/1`), Qwen3.8-27B Q8_0, `llama-bench -p 512,2048 -n 128 -r 3`, three rounds per route in
rotating order, 250 W power cap.

### llama.cpp: the fastest settings

The same three cards with P2P, tuned. The recipe is upstream llama.cpp with `-ub 2048`: prompts 8 to 11 % faster,
generation unchanged. The tables are in tokens per second. "The copy" in them is
[llama.cpp-vramshare](https://github.com/Cinderella-Man/llama.cpp-vramshare), a copy of llama.cpp with
tensor-parallel changes.

**Qwen3.8-27B Q8_0:**

| Cards, settings | Prompt 2048 | Prompt 8192 | Generation | Generation with 16k tokens in context |
|---|---|---|---|---|
| three, defaults | 1,704 | 1,674 | 55.0 | 53.0 |
| **three, `-ub 2048`** | **1,880-1,891** | **1,829** | **54.6-55.0** | **53.2** |
| two on CPU lanes, defaults | 1,821 | 1,787 | 42.5 | |
| two, `-ub 2048` | 1,970 | | 42.5 | |
| two, `-ub 2048` + the copy's split lanes and overlap | 1,987-1,996 | 1,924 | 42.5 | 41.2 |

```bash
export NCCL_P2P_LEVEL=SYS
llama-server -m Qwen3.8-27B-Q8_0.gguf -ngl 99 -sm tensor -ub 2048 -b 2048 -c 65536
```

- **`-ub 2048`** is upstream llama.cpp's micro-batch: 2,048 prompt tokens per step instead of 512, so a quarter as
  many all-reduces per prompt. Prompts +8-11 %, generation unchanged; `-ub 1024` gives less (1,815), `-ub 4096`
  nothing more.
- **Three cards for one server.** The two CPU-lane cards read prompts about 5 % faster (the chipset card's x4 link
  sets the pace of the three-card ring) but generate 23 % slower.
- **Leave NCCL's defaults alone.** `NCCL_PROTO=Simple` cuts generation to 46.9 (-14 %), `NCCL_ALGO=Tree` gives
  1,811 / 46.9, all-reduces in f32 (`GGML_CUDA_NCCL_BF16_MIN_NE=1000000000`) cut prompts to 1,267 (-33 %); all in
  bf16 changes nothing.
- **The llama.cpp copy's changes add little with P2P.** They were made for cards linked through system RAM, where
  they add 35 %
  ([llama-cpp.md](llama-cpp.md#more-speed-tensor-parallel-changes-in-a-llamacpp-copy-experimental)). Here the split lanes
  and the overlap add about 1 % to `-ub 2048` on two cards, and on three the overlap costs 0.7 % (the split lanes
  need exactly two cards). Upstream llama.cpp with `-ub 2048` is the recipe.
- **As a server** (the command above; two prompts of about 3,000 tokens, 128 tokens each, no prompt cache): 1,553-1,594
  tokens/s on prompts, 53.2-53.5 generating. It used 11.5 GB per card at `-c 65536`, so much longer contexts fit.
- Perplexity (16 chunks of 512): 6.3572 with the defaults, 6.3598 at `-ub 2048` (a larger batch rounds differently);
  the overlap gave the same chunks as the same chunks run one after another. Kernel log clean.

**Qwen3.8-Flash-Next** (mixture of experts, 177 B parameters, 3 B active per token), the biggest file that fits: an
IQ3_S quantisation of 77.9 GiB. Its 26.8 GiB per-layer token table stays in system RAM, so the cards hold 50.7 GiB;
unsloth's UD-Q4_K_XL would need 76.2 GiB on the cards. Two rounds per setting, the same binary:

| Split, `-ub` | Prompt 2048 | Generation | Prompt 2048 with 16k tokens in context | Generation with 16k tokens in context |
|---|---|---|---|---|
| layer (llama.cpp's default), 512 | 2,021-2,044 | 74.4-74.6 | 1,669-1,683 | 71.6-71.9 |
| layer, 2048 | 2,168-2,209 | 74.2-74.5 | 1,773-1,776 | 71.6-71.7 |
| tensor, 512 | 2,134-2,142 | 77.3-77.4 | 1,875-1,882 | 73.7-73.9 |
| **tensor, 2048** | **2,737-2,744** | **77.8-77.9** | **2,305-2,313** | **73.7-73.8** |

```bash
export NCCL_P2P_LEVEL=SYS
llama-server -m Qwen3.8-Flash-Next-IQ3_S-00001-of-00002.gguf -ngl 99 -sm tensor -ub 2048 -b 2048 -c 131072
```

- **Tensor split with `-ub 2048`:** prompts +34 % over llama.cpp's defaults (layer split), generation +5 %; 8,192-token
  prompts 2,665 tokens/s.
- **Memory is the limit.** `-c 131072` fits (23.3 of 24 GB per card); `-c 262144`, and `-ub 4096` with long prompts,
  run out of memory. As a server (two prompts of about 3,000 tokens, 128 tokens each): 1,817-2,121 tokens/s on
  prompts, 71.7-74.0 generating.
- **Keep the model file in RAM.** The token table is read from system RAM for every token. When another model's file
  had pushed part of it out of the page cache (121 GB of RAM in this machine), the same server fell to 113-151 / 24-44
  tokens/s, reading the table from disk. Leave room for the whole 78 GiB file, and load nothing big beside it.
- Perplexity (16 chunks of 512): 7.0050 with layer split, 6.9974 with tensor split (a different summation order).

**How it was measured.** The same three cards a day later (2026-11-27): patched driver, NCCL 2.32.6 with
`NCCL_P2P_LEVEL=SYS` (`via P2P/direct` on every channel), 250 W cap, `llama-bench -sm tensor`, three rounds per
setting in rotating order (two for the 8,192-token and 16k-context columns), tokens per second. llama.cpp:
[llama.cpp-vramshare](https://github.com/Cinderella-Man/llama.cpp-vramshare) `74ee0f3`, upstream `0ce7f213` with the
tensor-parallel changes of
[llama-cpp.md](llama-cpp.md#more-speed-tensor-parallel-changes-in-a-llamacpp-copy-experimental), built
like upstream (CUDA 13.5, sm_86, NCCL). With none of their settings on it measured the same as upstream (1,706 / 55.0
against 1,704 / 55.0).

### llama.cpp: speculative decoding

With speculative decoding a draft proposes the next few tokens and the model checks them in one step. On these
cards it raised generation by 69 % for Qwen3.8-27B and by 49 % for Qwen3.8-Flash-Next. The answers are still the
model's own, but not character-identical to plain decoding.

The same cards, driver and build on the same day, as a server (`llama-server -np 1 --jinja -c 32768` with the settings
above): ten chat requests (code, a story, a technical explanation, arithmetic and a bulleted rewrite of a given text,
twice each), temperature 0, 512 tokens each. Generation, tokens per second over all ten, and the share of drafted
tokens the model accepted:

**Qwen3.8-27B Q8_0:**

| Split, cards | No speculation | MTP, 3 tokens | Other drafts |
|---|---|---|---|
| **tensor, three** | 54.2-55.0 | **92.9** (56 %) | MTP 1 / 2 / 4 tokens: 78.7 / 90.8 / 89.1 (80 / 68 / 50 %) |
| tensor, three, NCCL through system RAM (`NCCL_P2P_DISABLE=1`) | 50.6 | 84.9 (56 %) | |
| tensor, two on CPU lanes | 42.2 | 73.5 (58 %) | |
| layer (llama.cpp's default), three | 28.5 | 58.6 (57 %) | DFlash2, 7 / 4 tokens: 76.9 / 69.0 (36 / 52 %) |

```bash
export NCCL_P2P_LEVEL=SYS
llama-server -m Qwen3.8-27B-Q8_0.gguf -ngl 99 -sm tensor -ub 2048 -b 2048 -c 65536 \
  --spec-type draft-mtp --spec-draft-n-max 3
```

- **MTP** (multi-token prediction) drafts with a layer the model already has: Qwen3.8-27B's GGUF carries one, so
  there is no second file. Three drafted tokens are the best here (the default of `--spec-draft-n-max`).
- **Generation +69 %**, most where the text is predictable: per request about 80 tokens/s for the story and the
  explanation, 78-90 for code, 103-119 for arithmetic and the rewrite of a given text.
- **P2P still counts.** Through system RAM the same speculation gives 84.9 (-9 %), with exactly the same drafted and
  accepted tokens: only the link differs.
- **Not character-identical to plain decoding.** At temperature 0 the answers part from the plain ones after a few
  hundred characters, at near-tie words: checking 4 tokens in one step rounds slightly differently from one token at
  a time. Plain decoding does the same when it moves to layer split or to two cards; P2P against system RAM gives
  identical text. Every token is still the model's own choice, and each setting gives the same answer every time.
- **DFlash2 needs layer split** in this llama.cpp: with `-sm tensor` it aborts at load
  (`ggml-backend-meta.cpp:578: GGML_ASSERT(src_ss[0].axis != GGML_BACKEND_SPLIT_AXIS_0)`), also with the draft on one
  card (`-devd`). With layer split z-lab's Qwen3.8-27B-DFlash2 draft (Q4_K_M, 1.1 GB) beats MTP, but tensor split
  with MTP is faster still.

**Qwen3.8-Flash-Next IQ3_S:**

| Split | No speculation | DFlash2, 3 tokens | Other |
|---|---|---|---|
| tensor | 74.9-75.8 | aborts (as above) | n-gram (`ngram-mod`): no gain on new text |
| **layer** | 71.7 | **112.6** (57 %) | DFlash2 2 / 4 / 5 / 7 tokens: 104.1 / 106.6 / 101.2 / 86.9 (63 / 48 / 40 / 32 %) |

```bash
llama-server -m Qwen3.8-Flash-Next-IQ3_S-00001-of-00002.gguf -ngl 99 -sm layer -ub 2048 -b 2048 -c 131072 \
  -md Qwen3.8-Flash-Next-DFlash2-Q8_0.gguf --spec-type draft-dflash2 --spec-draft-n-max 3
```

- **Generation +49 % over the best plain setting** (tensor split, 75.8), on every request: per request 92-117 for
  the story, the explanation and code, 135-142 for arithmetic and the rewrite. It fits at `-c 131072` (21.4 / 22.0 /
  23.8 GB: the last card nearly full) and runs as fast there.
- **Short drafts.** This mixture-of-experts model checks a draft cheaply but its draft misses more often than the
  27B's: 3 tokens is best, 7 gives 86.9, slower than plain on the story and the explanation.
- **The price is prompt speed**: layer split reads 2048-token prompts at 2,021-2,209 tokens/s against 2,737-2,744
  with tensor split (table above). For long prompts and short answers keep tensor split.
- **Layer split adds nothing up between the cards** (each passes one layer's output to the next), so NCCL is not used
  and the link should matter little for this recipe; it was not measured without P2P.
- No MTP for Flash-Next in llama.cpp: this IQ3_S has no MTP layer, and the separately published distilled MTP head
  (`mtp-Qwen3.8-Flash-Next-shared-distillG-Q8_0.gguf`) does not load (`tensor 'token_embd.weight' not found`: it
  borrows the target's tensors through a key llama.cpp does not read, upstream included as of 2026-11-26). The draft
  here is incoai's Qwen3.8-Flash-Next-DFlash2 (Q8_0, 652 MB).
- n-gram speculation drafts from text already in the context: nothing to find in a new answer (74.7 on the first round),
  a lot when a request repeats an earlier answer (275 tokens/s on the repeated arithmetic). Useful for rewrites of
  long text and repeated questions, not as a general setting.

## Three RTX 3090s on an X570 board, one behind the chipset (works)

**In short:** all three RTX 3090s reach each other directly, the one behind the chipset included, and every byte
arrived. Two of the cards have no Resizable BAR in their vBIOS and still got a full memory window. It ran first as a
trial load without a reboot, then as a boot install.

| | |
|---|---|
| Cards | GPU0 `04:00.0`: RTX 3090 24 GB, behind the X570 chipset, PCIe 4.0 x4 |
| | GPU1 `0a:00.0`: RTX 3090 24 GB, CPU lanes, PCIe 4.0 x8 |
| | GPU2 `0b:00.0`: RTX 3090 24 GB, CPU lanes, PCIe 4.0 x8 |
| Board | Gigabyte X570 AORUS ULTRA, Ryzen 9 5900X |
| Software | Ubuntu 26.04.1, kernel 7.0.0-43-generic, Ubuntu's 615.71.09 open modules, the fork at `b70b69c`, CUDA 13.5 |
| Who, when | a second machine of mine; trial load from 2026-11-25, boot install on 2026-11-30 |

The integrity test and the peer-memory test on this page were done on 2026-11-25 as a
**[trial load](glossary.md#trial-load-boot-install)** (procedure step 13): the machine had to stay up, so nothing was
installed for boot and it was not rebooted. The llama.cpp results are of 2026-11-26 and 2026-11-27, each section with
its date. **On 2026-11-30 it took the boot install** ([procedure step 16](procedure.md#16-boot-install-make-it-survive-a-reboot), with VRAMShare's
`nvidia-drm` change in the same build, [16c](procedure.md#16c-vramshare-too-one-build-one-install)) and one reboot:
[below](#the-boot-install-2026-11-30).

**Result:** the integrity test passed on all three pairs, and every card could allocate 23 GiB of its 24 with every
other card mapping it. Between the two cards on CPU lanes, 13.1 GB/s each way and 16.65 GB/s both ways at once; with
the card behind the chipset, 6.60 GB/s each way. Each pair's numbers:
[results/setups.md](../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md). llama.cpp on these cards: [above](#results).

**On the way:**

- All three cards showed a 256 MB window: [BAR1 on cards without Resizable BAR](#bar1-on-cards-without-resizable-bar).
- The machine had no `iommu=pt`, and the driver swap dropped its power limits: both in the same section.
- With the older build, a card could not map all of the other two cards' memory at once. The pinned `b70b69c` lifted
  that ([checked here](../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md)).

**Not tested:** a kernel update through apt (a second installed kernel stood in for it), NCCL's own `nccl-tests` on
three cards, long llama.cpp runs (hours of serving), prompts and contexts beyond 16k tokens with NCCL,
`tools/p2p_patterns`, and the driver's new log line for a refused window (a 3090 cannot fill another card's 32 GiB
window).

### BAR1 on cards without Resizable BAR

Two of these RTX 3090s have a vBIOS without [Resizable BAR](glossary.md#resizable-bar-above-4g-decoding), and all
three still got a full window, with no vBIOS update. The steps for your machine are in
[procedure.md step 4b](procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory). What happened here:

Step 1 asks for a BAR1 at least as large as each card's memory. On this machine all three showed 256 MB: Resizable BAR
was off in the BIOS, and the vBIOS of two cards did not offer more:

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do echo "$d $(sudo lspci -vv -s $d | grep -oE 'BAR 1: current size.*')"; done
```

```
0000:04:00.0 BAR 1: current size: 256MB, supported: 64MB 128MB 256MB
0000:0a:00.0 BAR 1: current size: 256MB, supported: 64MB 128MB 256MB
0000:0b:00.0 BAR 1: current size: 256MB, supported: 64MB 128MB 256MB 512MB 1GB 2GB 4GB 8GB 16GB 32GB
```

A card that lists `32GB` gets it from the BIOS setting. A card that does not would need a vBIOS update from its maker.
Instead, [geforce-bar1-resize](https://github.com/Cinderella-Man/geforce-bar1-resize), the tool the Turing cards use
(procedure.md step 4b), gave all three cards 32 GiB: by a plain resize on `0b:00.0`, and through the frame-buffer
size override in config space (`0x610`) on the other two, including the card behind the chipset. Its read-only check
shows the route per card:

```bash
sudo scripts/geforce-bar1-resize check --vram 24G 0000:04:00.0
```

```
  ok   S1 VSEC (ID 000b v1) at 0x600 in the capability chain
  ...
  ok   S6 type 0 endpoint
  switch  behind a PCIe switch: yes
  PLAN    arm 0x610 VAL=9, resize to 32768 MiB
  note    behind a PCIe switch: the plain resize usually fails with ENOSPC there
```

The note did not apply here: the kernel grew the chipset's windows by itself. Probably because an RTX 3090 has no USB-C
function next to the GPU, which is what blocked the Turing cards ([turing.md T2](procedure.md#t2-add-the-usb-c-pre-step)).
The tool lists every card but the RTX 3080 20GB as untested; on the 3090 it verified every step as it ran.

**How it was run here.** The tool normally runs at every boot, before the driver loads
([procedure.md step 4b](procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory)). Here, to avoid a reboot, it ran once by hand
with the driver unloaded (after [step 12](procedure.md#12-prepare-the-live-swap-stop-everything-that-reloads-the-stock-driver),
`rmmod` of the stock modules), as `geforce-bar1-resize record` while the driver was still loaded, then
`geforce-bar1-resize boot --card <address>` per card. The windows stay until the next reboot. Without a config file,
`record` also writes the `RMForceStaticBar1=0` line, but only for the cards it will enlarge through `0x610`
(`DRIVER_OPTION=auto`): a card that needs only the resize keeps static BAR1, and the driver refuses its pairs. Seen on
this machine on 2026-11-28, after a card swap left `04:00.0` resize-only. Write the line for every card afterwards, with
[step 11b](procedure.md#11b-driver-dynamic-bar1-for-each-card-rmforcestaticbar10)'s command. For a machine that keeps
P2P, install the tool as in procedure.md step 4b and reboot, as this machine did on 2026-11-30
([below](#the-boot-install-2026-11-30)); also done at boot in outside reports (two RTX 3090s on an X99 board,
[the report](../reports/xeon-e5-2690v4_huananzhi-x99-f8_2x-rtx3090.md)).

**IOMMU, also without a reboot.** This machine had no `iommu=pt`
([step 4](procedure.md#4-iommu-in-passthrough-mode)), the kernel option that lets traffic between two cards pass the
[IOMMU](glossary.md#iommu-passthrough-iommupt). With the driver unloaded and each card's HDMI audio function
unbound, the three cards' IOMMU groups were switched to passthrough through sysfs, until the next reboot:

```bash
echo identity | sudo tee /sys/kernel/iommu_groups/<group>/type
```

The integrity test then passed. For a lasting setup use step 4.

**Power limits.** This machine caps its cards at 250 W with a unit that runs `nvidia-smi -pm 1` and `-pl 250` at boot.
The driver swap dropped both, as [step 13](procedure.md#13-trial-load-nothing-is-installed-a-reboot-returns-to-stock)
warns: the tests above ran at the cards' default limits (350-420 W), and after the return to stock the unit had to run
again (`systemctl restart <unit>`).

### The boot install (2026-11-30)

P2P now comes back at every boot on this machine. After the install and one reboot:

- `geforce-bar1-resize` before the driver: `0000:04:00.0 resized to 32768 MiB (resize only, 0x610 untouched)`, and
  `armed and resized to 32768 MiB` for `0a:00.0` and `0b:00.0`;
- `iommu: Default domain type: Passthrough (set via kernel command line)`;
- the driver loaded once, 33 s into the boot, every module from `updates/p2p` with the build's `srcversion`;
  `peer_vidmem_dmabuf` `Y`;
- `p2p-check.sh` exit 0, `SETUP OK`; `topo -p2p r` `OK` on every pair; 0 [Xid](glossary.md#xid), the driver's
  error lines; the desktop, `nvidia-persistenced` and the 250 W power-limit unit running.

How it got there: the same machine (Ubuntu 26.04.1, kernel 7.0.0-44), in procedure order. The 615 packages were held
(none had been, after days of trial loads). `iommu=pt` was set (step 4). geforce-bar1-resize at `5033f43` was
installed with `--layout off --enable` and `DRIVER_OPTION=on` (step 4b). Its `check` said
`PLAN none: BAR1 already 32768 MiB` for all three, since the trial windows were still there. The fork at `85929ec`
was built with VRAMShare's `nvidia-drm` change (16c), loaded by hand with the boot's options and checked with the
integrity test (`ALL PASS` on all three pairs, about 12 minutes). udev and `nvidia-persistenced` went back to Ubuntu's
defaults right after that load. Then came `p2p-install.sh` and one reboot.

The same afternoon, a kernel change both ways and two more reboots ([procedure step 17](procedure.md#17-kernel-and-driver-updates)):
the machine's other kernel (7.0.0-43) booted once with the stock driver, the build was redone and installed for it, it
booted with the build, then the build went back to 7.0.0-44 by name from 7.0.0-43 and that kernel booted with it again.
Every boot: the windows resized before the driver, the driver loaded once, 0 Xid.

On 2026-12-11 the machine moved to driver 620.73.04 by
[procedure step 17](procedure.md#from-61571-09-to-62073-04): the build at `cfcccdc` with VRAMShare's change, the
trial load, the integrity test `ALL PASS` on all three pairs, the boot install and a reboot. The llama.cpp and NCCL
numbers on this page were measured with 615.71.09, except the comparison dated 2026-12-15 near the top (VRAMShare's
NCCL fork from release `.7` on), which ran with 620.73.04.

### NCCL and cards that were idle at the start (2026-12-01)

**In short:** an NCCL started while the cards had nothing to do ran its mid-sized all-reduces up to 2.4 times slower
over P2P, for the whole run. NVIDIA's NCCL 2.32.6 and 2.32.7 both did. VRAMShare's NCCL fork, from its release
`v2.32.7-vramshare.2`, does not, and was otherwise as fast over P2P
([troubleshooting](troubleshooting.md#nccl-slower-in-some-starts-than-in-others-the-cards-were-idle-when-it-started)).

The two cards on CPU lanes (GPU1 + GPU2), the boot install above (the patched 615.71.09), one process per card,
all-reduce over P2P. Each NCCL once started on idle cards (both slots at PCIe 1.0, waited for), once right after GPU
work (PCIe 4.0), µs:

| NCCL | idle at the start: 2 KB / 8 KB / 32 KB / 128 KB | busy at the start | the path chosen from |
|---|---|---|---|
| NVIDIA's 2.32.7 | 18.51 / 19.34 / 27.92 / 39.23 | 7.85 / 9.24 / 14.10 / 35.21 | idle 2 KB, busy 256 KB |
| NVIDIA's 2.32.6 | 18.32 / 19.44 / 27.74 / 38.87 | 7.96 / 8.73 / 13.74 / 34.87 | the same |

On 2026-12-02, the fork's release `v2.32.7-vramshare.2` as published against NVIDIA's NCCL 2.32.7, both over P2P
(`NCCL_P2P_LEVEL=SYS`, `NCCL_P2P_READ_ENABLE=1` on GPU1 + GPU2), every NCCL started after a warm-up, two rounds:

| | NVIDIA's 2.32.7 | the fork's release |
|---|---|---|
| llama.cpp (`-sm tensor`), Qwen3.8-27B UD-IQ2_XXS, GPU1 + GPU2: prompt (pp512) / generation (tg128), tokens/s | 1,866-1,878 / 72.7-73.4 | 1,867-1,872 / 73.6-74.1 |
| the same on all three cards | 1,723-1,733 / 82.9-83.9 | 1,731-1,734 / 84.6-84.7 |
| GPT-125M training (PyTorch DDP), ms per step: GPU1 + GPU2 / all three | 131.4 / 181.1-181.8 | 131.4-131.6 / 181.4-181.5 |
| all-reduce, 8 B to 512 B, µs: GPU1 + GPU2 / all three (24 B to 504 B) | 7.5-7.7 / 10.6-10.9 | 6.1-6.2 / 7.8-8.3 |
| all-reduce, 128 MiB, GB/s: GPU1 + GPU2 / all three | 10.53-10.54 / 6.33-6.35 | 10.53-10.54 / 6.21-6.28 |

Every result was checked, element by element. **Not tested:** the fork over P2P on other boards, and vLLM in this
comparison (its run was disturbed by another job and is to be repeated).

## Moved from this page

Sections that were on this page, for older links:

| Section | Now in |
|---|---|
| <a id="integrity-test"></a>Integrity test | [results/setups.md](../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md) |
| <a id="peer-memory-old-and-new-build"></a>Peer memory, old and new build | [results/setups.md](../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md) |
