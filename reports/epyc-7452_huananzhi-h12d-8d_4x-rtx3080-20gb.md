# Four RTX 3080 20 GB on a Huananzhi H12D-8D, EPYC 7452 (works)

**In short:** all six pairs passed at 26.3 GB/s each way. SGLang ran across all four cards, with no matching
run to say how much P2P helped. **Stop every program using the cards before the integrity test.** The first run
with a model still loaded ended in a hard reset of the whole machine.

| | |
|---|---|
| Result | works on all six pairs with the cards otherwise idle |
| CPU | AMD EPYC 7452, one socket, one NUMA node |
| Board | Huananzhi H12D-8D |
| Cards | 4x RTX 3080 20 GB (GA102, `10de:2206`), as bought, vBIOS 94.02.27.00.14. Each on a separate CPU host bridge, up to PCIe 4.0 x16, BAR1 grown to 32 GiB by geforce-bar1-resize |
| Switches, splitters, cables | no switch or chipset slot |
| Software | Ubuntu 24.04, kernel 6.8.0-155-generic, patched 615.71.09 at every boot, `RMForceStaticBar1=0` per card. The separate `gpu_unlock` 2.0.0 module was active too. No IOMMU setting on the kernel command line |
| Who, when | a reader, [geforce-dynbar1-p2p#8](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/8), 2026-12-21, not reproduced here |

**Result:** after the reader stopped the engine container, the [integrity test](../docs/glossary.md#integrity-test)
passed 264 cases per pair, 1,584 in all. It checked 1,403.6 GiB on each pair. The cards were capped at 250 W.
Every path crossed two host bridges on the same CPU (`NODE` in `nvidia-smi topo -m`).

| Pair, in GPU order | First to second, GB/s | Second to first, GB/s | Both ways at once, GB/s |
|---|---|---|---|
| 0 + 1 | 26.35 | 26.33 | 51.13 |
| 0 + 2 | 26.33 | 26.33 | 51.09 |
| 0 + 3 | 26.32 | 26.34 | 51.13 |
| 1 + 2 | 26.35 | 26.35 | 51.11 |
| 1 + 3 | 26.33 | 26.33 | 51.12 |
| 2 + 3 | 26.35 | 26.32 | 51.13 |

Those are copies by the cards' copy engines, 256 MiB 20 times. When a program on one card read the other card's
memory itself, it took much longer. In the last 4 GiB case on each pair, reads took 884-907 ms against
195-199 ms for writes ([full report](https://gist.github.com/Ven-Ayanami/ab68e5e1721308f9873abd983ee890b2), case 264).

SGLang with tensor parallel 4 gave the first token in 4.30 seconds for a 4,007-token prompt and generated about
78 tokens per second. A prompt of about 8,900 tokens took 5.03 seconds to the first token with part already cached.
The earlier run took 7.47 seconds for 8,948 tokens and generated 85.4 tokens per second. The runs used different prompt lengths,
so they cannot show a speedup.

**On the way:** the engine still held about 17.5 GB per card when the first test started. It crashed repeatedly,
then the machine reset. The log shows no normal shutdown. The reader suspected a hardware watchdog, but the
cause of the reset is unknown. The successful run used a prebuilt test binary from another machine.

**Not tested:** a controlled SGLang comparison with P2P off and on, several users at once, NCCL benchmarks or
this guide's current driver on this machine. The run used an older driver.
[NVIDIA's December bulletin](https://github.com/NVIDIA/product-security/blob/main/2026/5950/5950.md) lists
620.73.04 as the R620 update for CVE-2026-65152 and lists no fixed R615 version.
