# Arithmetic candidate waveform

`adder_core_candidate.vcd` is a fresh waveform from the current arithmetic RTL and the unchanged exhaustive testbench. The testbench completed all 1,024 cases and printed `PASS: All 1024 test cases passed.` This validates only the behavioral 4-bit arithmetic candidate; it does not verify the complete Intel 4004 CPU.

## Sources and simulator

- RTL: `rtl/arithmetic/adder_core.v`
- Testbench: `sim/arithmetic/adder_core_tb.v` (the existing verification testbench; no verification logic was changed)
- Waveform wrapper: temporary `adder_core_waveform_wrapper` module shown below. It instantiates the testbench and dumps its hierarchy.
- Simulator: Icarus Verilog and VVP 12.0 (stable)
- VCD timescale: `1ps`. The testbench declares `` `timescale 1ns/1ps `` and advances 1 ns per case.
- Recorded timestamps: 1,025, from 0 through 1,024,000 ps.
- Signal paths: 20 declarations across the wrapper, testbench, and DUT scopes.

## Signals

Testbench inputs are `acc_in` (4-bit accumulator operand), `adb_in` (4-bit second operand), `carry_in` (carry input), and `sub` (operation mode). `result` and `carry_out` are DUT outputs; `expected` is the testbench's 5-bit expected value. Integer signals `a`, `b`, `c`, and `s` are loop indices, and `tests_run` is the completed case count. The nested `dut` scope includes its port nets plus `operand_b` (the conditionally complemented second operand) and `arithmetic_result` (the 5-bit internal sum). Shared ports appear in both testbench and DUT scopes in the VCD hierarchy.

## Reproduce

Run these commands from the repository root. They create the wrapper, compiled simulator output, and newly generated waveform under `/tmp`; they do not overwrite the staged VCD. The wrapper dumps the current testbench hierarchy, so the testbench's own PASS check and `$fatal` failure behavior remain active.

```bash
WAVE_RUN_DIR="$(mktemp -d /tmp/intel4004-waveform.XXXXXX)"
cat > "$WAVE_RUN_DIR/adder_core_waveform_wrapper.v" <<EOF
module adder_core_waveform_wrapper;
    adder_core_tb test();

    initial begin
        \$dumpfile("$WAVE_RUN_DIR/adder_core_candidate.vcd");
        \$dumpvars(0, adder_core_waveform_wrapper);
    end
endmodule
EOF

iverilog -g2012 -s adder_core_waveform_wrapper \
  -o "$WAVE_RUN_DIR/adder_core_waveform.vvp" \
  rtl/arithmetic/adder_core.v \
  sim/arithmetic/adder_core_tb.v \
  "$WAVE_RUN_DIR/adder_core_waveform_wrapper.v"
vvp "$WAVE_RUN_DIR/adder_core_waveform.vvp"
```

Expected verification output includes:

```text
PASS: All 1024 test cases passed.
```

The committed VCD was generated from the current RTL and testbench hierarchy. The reproduction command writes a separate VCD in its unique temporary directory; compare it with the committed artifact if desired. It is not the older VCD artifact previously present in the local research workspace.
