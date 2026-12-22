# RTX 5080 + RTX 5060 Ti 8 GB on an MSI MAG X870 TOMAHAWK WIFI (works with limits)

**In short:** Basalt sent data straight between the cards for 28 pairs of layers. It generated 98-120 tokens per
second, with no run through system RAM to compare it with. The two RTX 50 chips needed the chip shim. Copies
into the RTX 5060 Ti in the chipset slot ran at 2.46 GB/s, against 6.17 GB/s out of it.

| | |
|---|---|
| Result | works with limits |
| CPU | AMD Ryzen 7 9800X3D, one socket |
| Board | MSI MAG X870 TOMAHAWK WIFI (MS-7E51, AMD X870), BIOS 1.A93, 62 GB RAM |
| Cards | GPU 0 RTX 5080 16 GB (GB203) on CPU lanes, PCIe 5.0 x16, BAR1 16 GiB. GPU 1 RTX 5060 Ti 8 GB (GB206) behind the chipset, PCIe 4.0 x4, BAR1 8 GiB |
| Switches, splitters, cables | no add-in switch, splitter or cable reported |
| Software | Ubuntu 26.10, kernel 7.3.0-15-generic, NVIDIA 620.73.04 open modules, CUDA 13.5, `iommu=pt`, Resizable BAR on |
| Who, when | anonymous, [issue 22](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/22), 2026-12-20 and [follow-up](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/22#issuecomment-7929212468) on 2026-12-21, not reproduced here |

**Result:** Basalt ran Mistral-5-Nano-Preview-MXFP4 with `gpu=0,1`, `gpu-mode=peer`, an FP8 KV cache,
a 262,144-token context and 512 MiB reserved. Some of the prompt still went through system RAM.

Every mode the reader ran in [`p2p_patterns`](../tools/p2p_patterns.cu) returned `DATA OK`.

| Test | Sizes, MiB | GB/s at the largest size |
|---|---|---|
| RTX 5080 reads the RTX 5060 Ti (`r01`) | 1, 16, 64 | 1.84 |
| RTX 5060 Ti reads the RTX 5080 (`r10`) | 1, 16, 64 | 4.94-5.81 |
| Both cards' copy engines read at once (`cerbi`) | 1, 16, 64 | 2.28-2.30 per transfer |
| Both copy engines write at once (`cewbi`) | 1, 16, 64 | 2.28 per transfer |
| RTX 5080 reads while the RTX 5060 Ti writes (`rw`) | 1, 16 | 1.54 |

**Follow-up, 2026-12-21.** With the copy engines moving data one way at a time, the slow direction was always
RTX 5080 to RTX 5060 Ti. The speed stayed the same whether the sending card pushed or the receiving card pulled.
All copies checked out. Another [X870 board with two RTX 30 cards](ryzen7-9800x3d_msi-pro-x870-p-wifi_rtx3090ti_rtx3090-chipset.md)
also copied more slowly into the chipset card. The cause is still open.

**On the way:** `nvidia-smi` offered reads and writes, but CUDA refused the pair. The reader loaded
`tools/turing/libchipid-shim.so` with `LD_PRELOAD` and `P2P_CHIP_IMPL_MAP=0x1b0:0x6:0x3` so CUDA saw the same
chip on both cards. Without the shim, `which-setup.py --test` still reported no CUDA peer access.

The reader's driver settings included `NVreg_EnableResizableBar=1` and this `NVreg_RegistryDwords` value.
The reader used 49 MiB on this machine. Other cards can need a different value.

```
ForceP2P=0x11;RMForceP2PType=1;RMPcieP2PType=1;RMForceStaticBar1=1;RMIncreaseRsvdMemorySizeMB=49
```

Reversing the shim mapping, changing PCIe power management and disabling other chipset devices made little
difference. With the RTX 5060 Ti's maximum PCIe payload raised from 128 to 256 bytes, the driver reported a
GSP timeout when the test started. The reader put it back to 128 bytes.

**Not tested:** both cards' kernels reading each other at once (`rbi`), NCCL, PyTorch or Basalt with P2P off.
