# Two RTX 3060 12 GB on a Huananzhi X79 ZHIZUN, Xeon E5-1680 v2 (works)

**In short:** both cards copied at 10.3 GB/s each way through the CPU's PCIe 3.0 slots. Adding up the two cards'
results with [NCCL](../docs/glossary.md#nccl) was 21 % faster at 1 GiB than on the stock driver. There is no
measurement with a model yet. The board already had a modified BIOS for Resizable BAR.

| | |
|---|---|
| Result | works |
| CPU | Intel Xeon E5-1680 v2, one socket |
| Board | Huananzhi X79 ZHIZUN (Intel X79), BIOS 4.6.5, 31 GB RAM |
| Cards | 2x RTX 3060 12 GB (GA106, `10de:2504`), each on its own CPU root port at PCIe 3.0 x16, BAR1 16 GiB each. A Radeon PRO WX 2100 drove the screen |
| Switches, splitters, cables | none for the pair |
| Software | CachyOS, kernel 7.3.9-1-cachyos, CUDA 13.5.1, IOMMU and Secure Boot off. This guide's patched driver 620.73.04 at every boot, `RMDynBar1P2PEnable=1` on each card |
| Who, when | a reader, [issue 21](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/21) and [geforce-dynbar1-p2p#7](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/7), 2026-12-20, not reproduced here |

**Result:** after the reboot, CUDA offered peer access both ways. The [integrity test](../docs/glossary.md#integrity-test)
passed all 264 cases, 1,403.6 GiB checked. Copies ran at 10.29 / 10.28 GB/s, 18.47 GB/s both ways at once.
The shorter `which-setup.py --test` check passed too, at 10.26 GB/s each way for 64 MiB.

With `NCCL_P2P_LEVEL=PHB`, `all_reduce_perf` used `via P2P/direct pointer` and found no wrong results.
It ran from 8 bytes to 1 GiB, doubling the size each time.

| NCCL bus bandwidth, GB/s | Stock driver | Patched driver |
|---|---|---|
| 1 GiB, both columns of the test | 7.53 / 7.54 | 9.13 / 9.12 |
| Average over all sizes | 2.81 | 4.05 |

**On the way:**

- The owner had already enabled Resizable BAR using [ReBarUEFI](https://github.com/xCuri0/ReBARUEFI).
  Both memory windows were large enough before the driver change.
- The CachyOS kernel was built with Clang and ThinLTO. The module build needed `LLVM=1 LD=ld.lld`.
  A `chwd` file put the stock modules in the boot image. A `mkinitcpio` drop-in filtered `nvidia*` out of
  `MODULES`, leaving both boot images free of NVIDIA modules.
- A service ran `nvidia-smi` every second during the trial load. The stock modules came back and
  [`nvidia-uvm.ko: File exists`](../docs/troubleshooting.md#nvidia-uvmko-file-exists-during-the-swap)
  stopped the swap. The owner stopped the service and temporarily blocked automatic loading in `/run/modprobe.d`.
  They removed the block before checking the driver or trying to restore it.

**Not tested:** the original BIOS, or llama.cpp or vLLM with P2P off and on.
