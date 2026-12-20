# tools

- **What you get:** the programs the guides run on your machine.
- **Who it is for:** you are following [the procedure](../docs/procedure.md) and want to know what a tool does, or
  you want to check your own pair of cards.

**Ask your machine which setup fits**

- [`which-setup.py`](which-setup.py): which setup fits the cards in this machine. It asks the questions of the
  README's picture as one command, and with `--test` checks a copy between each pair byte for byte (copies only: not
  the reads and writes programs on the cards make, for which `p2p_patterns` has `r01` and `r10`).
- [`ci/`](ci): the checks that run on every change and every day, with no GPU:
  [![check](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/actions/workflows/check.yml/badge.svg)](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/actions/workflows/check.yml). `test_which_setup.py` runs `which-setup.py` on made-up machines (two
  generations with and without a patched `libcuda`, Intel desktop CPUs, a PCIe switch, a pair losing data in
  `--test`, ...) and checks what each is told; `check-links.py` checks every link into this repository and into
  VRAMShare; `check-versions.py` checks that the driver version and the pins named anywhere a reader acts on match
  [the procedure](../docs/procedure.md).

**Check that P2P works, and how fast**

Seven small CUDA programs:

- [`p2p_access.cu`](p2p_access.cu): the peer access matrix.
- [`p2p_bandwidth.cu`](p2p_bandwidth.cu): P2P bandwidth.
- [`pcie_bandwidth.cu`](pcie_bandwidth.cu): host-GPU bandwidth.
- [`p2p_patterns.cu`](p2p_patterns.cu): peer access patterns with the data checked, which find traffic a pair cannot
  carry. Its read modes compare every word read. Its copy modes send the same data for the whole run and compare once
  at the end, so they catch copies that never arrive, not one lost in between.
- [`p2p_iomem.cu`](p2p_iomem.cu): P2P without CUDA's peer access, through the other card's BAR1 registered as I/O
  memory: route 2 of [mixed-generations.md](../docs/mixed-generations.md#route-2-io-memory-without-cuda-peer-access)
  (Turing + Ampere, for example).
- [`staged_baseline.cu`](staged_baseline.cu): a copy through system memory, the baseline.
- [`p2p_peermap.cu`](p2p_peermap.cu): how much each card can allocate with every other card mapping it.

**Run your program**

- [`vllm-volta`](vllm-volta): vLLM tensor parallelism with a Tesla V100 beside newer cards, for volta-forever's
  release v0.1.6. It starts a process per card, the V100's through volta-forever. volta-forever's `main` needs no
  script: vLLM's own start, every card through `vf` ([pascal-and-volta.md](../docs/pascal-and-volta.md)).

**Helpers for particular cards**

- [`turing/`](turing): the two Turing helpers, `gpu-usbc-off` and `chipid-shim.c` ([turing.md](../docs/turing.md)).
- [`riser/`](riser): a boot service for cards on PCIe x1 risers
  ([troubleshooting](../docs/troubleshooting.md#cards-fall-off-the-bus-after-p2p-loadsh-xid-79)).

**Pinned code**

Pinned submodules: NVIDIA's `cuda-samples`, `nvbandwidth`, `nccl` and `nccl-tests`, and aikitoria's
`open-gpu-kernel-modules` (for its `libcuda` patch).
