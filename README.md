# 4-Bit Arithmetic RTL Candidate — Engineering Verification

This repository is an independent educational engineering example centered on a **behavioral 4-bit adder/subtractor candidate**. It is not original Intel 4004 CPU RTL, does not implement a complete Intel 4004 CPU, and does not reconstruct the original chip's transistor network or physical layout. The project does not claim Intel endorsement or affiliation.

## Contents

- [`rtl/arithmetic/adder_core.v`](rtl/arithmetic/adder_core.v): combinational 4-bit add/subtract candidate with carry input and carry output.
- [`sim/arithmetic/adder_core_tb.v`](sim/arithmetic/adder_core_tb.v): exhaustive testbench for the candidate's input space.
- [`docs/arithmetic/verification_report.md`](docs/arithmetic/verification_report.md): functional test description and recorded result.
- [`docs/waveforms/adder_core_candidate.vcd`](docs/waveforms/adder_core_candidate.vcd): waveform generated from the current RTL and testbench using a temporary wrapper.
- [`docs/waveforms/README.md`](docs/waveforms/README.md): waveform signals, simulator details, and reproduction instructions.
- [`results/arithmetic/visualization/adder_core_yosys.dot`](results/arithmetic/visualization/adder_core_yosys.dot), [PNG](results/arithmetic/visualization/adder_core_yosys.png), and [SVG](results/arithmetic/visualization/adder_core_yosys.svg): generic synthesized-logic visualization of this candidate.
- [`results/arithmetic/adder_core_yosys.log`](results/arithmetic/adder_core_yosys.log): saved synthesis log.
- [`scripts/visualize_synth_netlist.py`](scripts/visualize_synth_netlist.py): helper for rendering a synthesized Verilog netlist.

The diagrams show generic logic produced from the candidate RTL. They do not depict Intel 4004 circuitry.

## Requirements

- Icarus Verilog (`iverilog` and `vvp`) for simulation.
- Yosys for synthesis and structural checking.
- Python 3 for the optional visualization helper; Graphviz's `dot` is required to render its output.

The saved synthesis log was produced with Yosys 0.33. Other versions may produce different formatting or cell statistics.

## Run the exhaustive testbench

From the repository root:

```sh
iverilog -g2012 -o /tmp/adder_core_test \
  rtl/arithmetic/adder_core.v \
  sim/arithmetic/adder_core_tb.v
vvp /tmp/adder_core_test
```

The testbench checks 16 values of A × 16 values of B × 2 carry inputs × 2 operation modes: **1,024 combinations**. A mismatch prints the test number, inputs, actual output, and expected output, then calls `$fatal(1, ...)`; a failing simulation exits non-zero. The success summary appears only after every case passes:

```text
PASS: All 1024 test cases passed.
```

This result verifies the candidate's specified arithmetic behavior only. It does not verify a complete Intel 4004 CPU.

## Run synthesis and check the candidate

```sh
YOSYS_RUN_DIR="$(mktemp -d /tmp/adder_core_yosys.XXXXXX)"
yosys -p "read_verilog rtl/arithmetic/adder_core.v; hierarchy -top adder_core; synth -top adder_core; check -assert; stat; write_verilog -noattr $YOSYS_RUN_DIR/adder_core.v"
```

The generated netlist is written under `/tmp`. The saved log is a historical synthesis record; separately, independent validation with `check -assert` reported zero problems. The check and generic cell statistics concern this arithmetic candidate only, not the original processor.

## Waveform

The included VCD was generated from the current RTL and unchanged testbench through a temporary waveform wrapper. Follow [`docs/waveforms/README.md`](docs/waveforms/README.md) to reproduce it. Reproduction writes the new wrapper, executable, and VCD under `/tmp`, leaving the included waveform untouched.

## Scope and limitations

- This is a behavioral arithmetic candidate, not original Intel RTL.
- No complete Intel 4004 CPU, instruction set, or CPU-level testbench is included.
- Exhaustive checking covers the candidate's 1,024 input combinations, not the historical CPU.
- Generic synthesis and its diagrams are not a historical gate or transistor count.
- No original transistor-level equivalence, mask reconstruction, fabrication, or original physical layout is claimed.

## Authorship and licensing

No `LICENSE` file is included. Before redistribution, the project owner must confirm authorship or permission for the RTL, testbench, documentation, waveform, synthesis artifacts, and visualization script, then decide what license (if any) to apply. This README does not establish ownership or redistribution rights.
