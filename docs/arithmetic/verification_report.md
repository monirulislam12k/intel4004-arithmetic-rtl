# 4-Bit Arithmetic Candidate — Verification Report

## 1. Project Overview

This report documents functional verification of an experimental, behavioral 4-bit ADD/SUB arithmetic candidate. It is an independent educational engineering example, not original Intel 4004 CPU RTL.

**Scope:** This RTL has not been proven equivalent to the Intel 4004 transistor-level implementation and is not a complete Intel 4004 CPU reconstruction.

## 2. RTL Module

File: `rtl/arithmetic/adder_core.v`

Module: `adder_core`

### Inputs
- `acc_in[3:0]` — 4-bit accumulator input
- `adb_in[3:0]` — 4-bit operand input
- `carry_in` — Carry input
- `sub` — ADD/SUB operation selector

### Outputs
- `result[3:0]` — 4-bit arithmetic result
- `carry_out` — Carry output

## 3. Functional Equations

### Addition

When `sub = 0`:

\[
R = A+B+C_{in}
\]

### Subtraction

When `sub = 1`:

\[
R = A+\overline{B}+C_{in}
\]

The arithmetic result is 5 bits wide. The lower four bits represent the result, and the most significant bit represents carry-out.

## 4. Verification Method

The testbench exhaustively tests:

- 16 possible values of A
- 16 possible values of B
- 2 possible carry-in values
- 2 operation modes (ADD and SUB)

Total test cases:

\[
16 \times 16 \times 2 \times 2 = 1024
\]

Each simulation result is compared against an independently calculated expected value.

## 5. Simulation Environment

- HDL: Verilog
- Simulator: Icarus Verilog
- Testbench: `sim/arithmetic/adder_core_tb.v`
- RTL: `rtl/arithmetic/adder_core.v`

### Simulation Commands

```bash
iverilog -g2012 -o /tmp/intel4004-adder-test rtl/arithmetic/adder_core.v sim/arithmetic/adder_core_tb.v
vvp /tmp/intel4004-adder-test
```

## 6. Verification Results

| Test Category | Test Cases | Result |
|---|---:|---|
| ADD | 512 | PASS |
| SUB | 512 | PASS |
| Total | 1024 | PASS |

Simulation output:

```text
PASS: All 1024 test cases passed.
```

## 7. Conclusion

The current functional ADD/SUB reference model passed all 1024 exhaustive test cases.

This confirms that the implemented reference model behaves consistently with its specified arithmetic equations for all tested input combinations.

## 8. Remaining Work

**Verification status:** The behavioral candidate passed its exhaustive 1,024-case test. This result does not establish equivalence to an Intel 4004 circuit or verify CPU behavior.
