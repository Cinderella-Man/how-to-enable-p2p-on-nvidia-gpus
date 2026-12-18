# Six RTX 2080 Ti 22 GB behind a PEX88064 switch on a Huananzhi X99-F8, Turing on driver 620 (works with limits)

**In short:** six RTX 2080 Ti 22 GB, all behind one PCIe switch card, got P2P on all 15 pairs with this guide's
patched driver 620.73.04. It is the first Turing machine on that driver version. A 35B model split across all six
generated about a third faster over P2P than through system RAM, and read long prompts 25-42 % faster. With larger
batches (`-ub 1024`) a card locked under the long transfers between the cards, and only a reboot brought it back.
At `-ub 768` it ran for hours.

| | |
|---|---|
| Result | works with limits |
| CPU | Intel Xeon E5-2695 v4, one socket; 128 GB DDR4-2400 |
| Board | HUANZHI X99-F8 GAMING (Intel X99), BIOS 5.11 |
| Cards | 6x RTX 2080 Ti modified to 22 GB (TU102: four `10de:1e07`, two `10de:1e04`), all behind the switch at PCIe 3.0 x8 each, BAR1 grown to 32 GiB at boot; NVLink bridges on GPU 0 + 1, 2 + 3 and 4 + 5 (two links each); a GeForce 210 for the screen, not used for compute |
| Switches, splitters, cables | a Broadcom PEX88064 switch card in the CPU's x16 slot (PCIe 3.0 to the CPU on this board), x8 to each card |
| Software | Ubuntu 26.04.1, kernel 7.0.0-48; this guide's patched driver 620.73.04 (the fork at `cfcccdcd`), installed at every boot with geforce-bar1-resize, per card `RMForceStaticBar1=0` and `RMDynBar1P2PEnable=1`; CUDA 13.5, NCCL 2.32.7; llama.cpp `7b6f97fc5`; IOMMU off (`intel_iommu=off`), `pci=realloc,disable_acs_redir=on`, `pcie_aspm=off`, `video=efifb:off`, `hpmemsize=8G hpmmiosize=256M` |
| Who, when | [mia-letum](https://github.com/mia-letum), [issue 12](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/12), 2026-12-18; not reproduced here |

**Result:**

- **P2P offered** on all 15 pairs (`nvidia-smi topo -p2p r`: `OK`). `nvidia-smi topo -m` shows `NV2` inside the three
  bridged pairs and `PXB` (through the switch) between all others. The NVLink links showed no CRC, replay or recovery
  errors, checked again after the crashes. The [integrity test](../docs/glossary.md#integrity-test) was not run on
  this build, so the data was not checked byte for byte.
- **llama.cpp across all six:** llama-server with Qwen4-35B-A3B UD-Q8_K_XL (about 59 GB) in tensor split
  (`--split-mode tensor --tensor-split 1,1,1,1,1,1`), a 1,048,576-token context, `--parallel 2`, `--batch-size 8192`,
  flash attention, f16 cache; NCCL's ring over six cards, about 12 channels. Tokens per second:

| Setup | Generation, 512 / 2,048 tokens | Prompts of 22.5k / 56k / 171k tokens | Stable |
|---|---|---|---|
| P2P, `-ub 768` | 70.1 / 75.0 | 1,840-2,082 / 1,877-1,905 / 1,262-1,273 | yes, hours of daily use |
| P2P, `-ub 1024` | - | - | **no: a card locks** |
| System RAM (`NCCL_P2P_DISABLE=1`), `-ub 1024` | 53.4 / 56.2 | 1,469 / 1,358 / 1,000 | yes |

- **P2P against system RAM**, each at the batch size that ran: generation +31-33 %, prompts +25 % to +42 %.
- **The lock at `-ub 1024`:** the program stopped with `CUDA error: unspecified launch failure`, at whatever call came
  next (NCCL's all-reduce, cuBLAS, a copy, a CUDA graph). A different card failed in different runs. The kernel log,
  shortened:

```
NVRM: kgmmuInvalidateTlb_GM107: TLB invalidation failed waiting for prior invalidate (status=0x0000000f), ...
NVRM: GPU0 dmaFreeMapping_GM107: error updating VA space.
NVRM: GPU0 virtmemDestruct_IMPL: VirtualMemory memmgrFree failed, ...
NVRM: _nvGpuOpsDynBar1Destroy: METHOD3: GPU0 lock acquire failed (0x26); leaking BAR1 range of peer window ...
NVRM: kgmmuInvalidateTlb_GM107: TLB invalidation failed waiting for prior invalidate (status=0x00000065), ...
NVRM: kwdtWatchdog_IMPL: RC watchdog: GPU is probably locked!  Notify Timeout Seconds: 7
```

  The `leaking BAR1 range` line repeated 24 times and more. Every crash needed a full reboot
  ([troubleshooting](../docs/troubleshooting.md#a-card-locks-under-long-p2p-transfers-tlb-invalidation-failed-then-gpu-is-probably-locked)).
- **What the reader changed at `-ub 1024`**, one setting at a time, each after a full reboot:

| NCCL setting | Result |
|---|---|
| none (P2P between all cards) | locked about 15 s into a 56k-token prompt, after 32k tokens |
| `NCCL_PROTO=ll128` | locked at the first request |
| `NCCL_P2P_LEVEL=nvl` (P2P over the NVLink bridges only, system RAM between the pairs) | locked at the first request, **and also at `-ub 768`**, where the default ran |
| `NCCL_BUFFSIZE=1048576` | locked at once |
| `NCCL_CUMEM_ENABLE=0` | locked after the first 8k-token chunk |
| `NCCL_P2P_DISABLE=1` (system RAM between all cards) | stable, slower (the table above) |

- **The hardware is an unlikely cause:** the cards and the power supply were swapped earlier, the failing card
  changes from run to run, and the system RAM route is stable at the same batch size. The switch is not ruled out.

**On the way:** nothing else reported.

**Not tested:** the integrity test on this build; the same machine on driver 615.71.09, where Turing was verified
([turing.md](../docs/turing.md)); nccl-tests without llama.cpp; `NCCL_WIN_ENABLE=0`, `NCCL_LEGACY_CUDA_REGISTER=1`,
`NCCL_MAX_NCHANNELS=8`. Why the card locks is not known yet.
