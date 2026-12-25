# RTX 5080 + RTX 5060 Ti 8 GB on an MSI MAG X870 TOMAHAWK WIFI (works with limits)

**In short:** On these two cards, Basalt build `4927d6ffcf` read long prompts faster through system RAM.
With direct access between the cards (P2P), it read about 70 % fewer tokens per second at 32K and 64K.
Conversation speed barely changed.
The RTX 5080 alone was fastest on both long prompts and at generating conversation and prose.

| | |
|---|---|
| Result | works with limits |
| CPU | AMD Ryzen 7 9800X3D, one socket |
| Board | MSI MAG X870 TOMAHAWK WIFI (MS-7E51, AMD X870), BIOS 1.A93, 62 GB RAM |
| Cards | GPU 0 RTX 5080 16 GB (GB203) on CPU lanes, PCIe 5.0 x16, BAR1 16 GiB. GPU 1 RTX 5060 Ti 8 GB (GB206) behind the chipset, PCIe 4.0 x4, BAR1 8 GiB |
| Switches, splitters, cables | no add-in switch, splitter or cable reported |
| Software | Ubuntu 26.10, kernel 7.3.0-15-generic, NVIDIA 620.73.04 open modules, CUDA 13.5, `iommu=pt`, Resizable BAR on |
| Who, when | A reader, [issue 22](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/22) on 2026-12-20, [copy tests](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/22#issuecomment-7929212468) on 2026-12-21, [Basalt comparison](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/22#issuecomment-7965684542) on 2026-12-22 and [prompt logs](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/22#issuecomment-8032821977) on 2026-12-24. I have not reproduced these runs. |

## Basalt with and without P2P, 2026-12-22

The two different RTX 50 chips needed a small library (the chip shim) to enable P2P. The reader ran
Mistral-5-Nano-Preview-MXFP4 on both cards with and without the shim, then on the RTX 5080 alone.
Both two-card runs used `gpu=0,1` and `gpu-mode=peer`. Basalt reported direct exchange during generation
with the shim and exchange through system RAM without it.

The [reader's results](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/22#issuecomment-7965684542)
are tokens per second, mean ± standard deviation over three runs. Higher is faster.

| Test | Both cards, P2P on | Both cards, P2P off | RTX 5080 alone |
|---|---:|---:|---:|
| Read prompt, 16K | 2,699 ± 913 | 11,040 ± 312 | 10,557 ± 1,615 |
| Read prompt, 32K | 3,215 ± 3 | 10,949 ± 49 | 11,215 ± 74 |
| Read prompt, 64K | 3,177 ± 34 | 10,634 ± 50 | 11,042 ± 47 |
| Generate conversation | 149 ± 3 | 147 ± 4 | 159 ± 4 |
| Generate structured text | 639 ± 41 | 601 ± 15 | 626 ± 5 |
| Generate prose | 158 ± 4 | 154 ± 3 | 177 ± 3 |

Basalt build `4927d6ffcf` used an FP8 KV cache, a 262,144-token context limit, 512 MiB reserved and seed 7.
The 16K, 32K and 64K tests read 14,856, 29,681 and 59,331 tokens respectively. The first 16K run was
unusually slow with P2P on and on the RTX 5080 alone. For prose on the RTX 5080 alone, the table uses
the attached terminal output (177 ± 3). The comment lists 177 ± 4.

### How Basalt read the prompt, 2026-12-24

The [saved logs](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/22#issuecomment-8032821977)
show which route Basalt chose for the RTX 5060 Ti's weights in the two dual-card runs.
The line about 28 layers describes generation. For long prompts, Basalt [chooses the route separately](https://github.com/jesdga95/basalt/blob/4927d6ffcfea6725c3ea1d7137b99977faa835bd/src/models/mistral5/prompt.cpp#L109-L113).

| Chip shim | Direct copies in the log | Route to the RTX 5080 |
|---|---|---|
| On | `1 of 1` | RTX 5060 Ti → RTX 5080 |
| Off | `0 of 1` | RTX 5060 Ti → system RAM → RTX 5080 |

The count refers to cards. Basalt always adds `the others through the host` to this line.
At `1 of 1`, the RTX 5060 Ti was the only source card and Basalt chose direct copies from it.

In both runs the RTX 5060 Ti held 2,146 experts (parts of the model). Of the 512 experts per layer,
74 were on the RTX 5060 Ti and 438 in system RAM. The RTX 5080 cached an average of 71 copies per layer
with the shim and 70 without it. It still needed data from RAM in both runs.

Both logs show passes of two chunks each, with 7,680 or 8,192 rows per chunk. Basalt copies the weights
it needs from outside the RTX 5080 once per pass. Neither excerpt shows a warning about layers
Basalt could not pin in RAM or a fallback to the smaller chunks it uses for generation.
The reader sorted the lines and removed duplicates, so the number of passes per prompt is unknown.

**Why did reading slow down?** The cause is still open. [This build](https://github.com/jesdga95/basalt/blob/4927d6ffcfea6725c3ea1d7137b99977faa835bd/src/models/mistral5/prompt.cpp#L538-L613)
copies the weights from the RTX 5060 Ti to the RTX 5080. That was the faster direction in the separate
copy tests below. The logs show no transfer speeds during prompt reading and do not establish that
the chipset caused the slowdown.

Basalt borrowed up to 6.41 GiB from the RTX 5080's expert cache with the shim. Since this build, Basalt
[changed where it puts incoming weights when there is enough free VRAM](https://github.com/jesdga95/basalt/pull/4452)
and [added a way to keep the second card awake during long reads](https://github.com/jesdga95/basalt/pull/4457).
The reader has not reported results with either change on this pair.

## Original result, 2026-12-20

In the first run, the reader used the same model, two-card mode, FP8 cache, context limit and VRAM reserve.
With the shim, Basalt exchanged data directly across 28 layers and generated 98-120 tokens per second.
The reader reported that some prompt data still went through system RAM. That run had no comparison with P2P off.

Every mode the reader ran in [`p2p_patterns`](../tools/p2p_patterns.cu) returned `DATA OK`.

| Test | Sizes, MiB | GB/s at the largest size |
|---|---|---|
| RTX 5080 reads the RTX 5060 Ti (`r01`) | 1, 16, 64 | 1.84 |
| RTX 5060 Ti reads the RTX 5080 (`r10`) | 1, 16, 64 | 4.94-5.81 |
| Both cards' copy engines read at once (`cerbi`) | 1, 16, 64 | 2.28-2.30 per transfer |
| Both copy engines write at once (`cewbi`) | 1, 16, 64 | 2.28 per transfer |
| RTX 5080 reads while the RTX 5060 Ti writes (`rw`) | 1, 16 | 1.54 |

**Follow-up, 2026-12-21.** The copy engines moved data at 2.46 GB/s from the RTX 5080 to the RTX 5060 Ti
in the chipset slot and 6.17 GB/s the other way. The speed stayed the same whether the sending card pushed
or the receiving card pulled. All copies checked out.
Another [X870 board with two RTX 30 cards](ryzen7-9800x3d_msi-pro-x870-p-wifi_rtx3090ti_rtx3090-chipset.md)
also copied more slowly into the chipset card. The cause is still open.

## Setup and limits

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

On 2026-12-22 the reader reported a small improvement in copy speed after changing the BIOS IOMMU setting
from `Compatible` to `Enabled`. Copies into the chipset card were still slower.

**Not tested:** both cards' kernels reading each other at once (`rbi`), NCCL or PyTorch. The reader did
not report a check that Basalt generated the same answers across the three setups.
