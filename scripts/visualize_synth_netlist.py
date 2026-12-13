#!/usr/bin/env python3
"""Render the scalar Boolean assignments in a Yosys Verilog netlist."""

from __future__ import annotations

import argparse
import re
import subprocess
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


TOKEN = re.compile(r"\s*(~|\^|\||&|\(|\)|[A-Za-z_$][\w$]*(?:\[\d+\])?)")
PRECEDENCE = {"|": 1, "^": 2, "&": 3}
GATE_NAMES = {"~": "NOT", "&": "AND", "|": "OR", "^": "XOR"}


@dataclass
class Expr:
    op: str
    value: str | None = None
    left: "Expr | None" = None
    right: "Expr | None" = None


def parse_expr(source: str) -> Expr:
    tokens = [m.group(1) for m in TOKEN.finditer(source)]
    if "".join(tokens) != re.sub(r"\s+", "", source):
        raise ValueError(f"Unsupported expression syntax: {source}")
    pos = 0

    def parse(min_prec: int = 0) -> Expr:
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError(f"Unexpected end of expression: {source}")
        token = tokens[pos]
        pos += 1
        if token == "~":
            node = Expr("~", left=parse(4))
        elif token == "(":
            node = parse(0)
            if pos >= len(tokens) or tokens[pos] != ")":
                raise ValueError(f"Unclosed parenthesis: {source}")
            pos += 1
        elif re.match(r"[A-Za-z_$]", token):
            node = Expr("wire", value=token)
        else:
            raise ValueError(f"Unexpected token {token!r} in {source}")

        while pos < len(tokens) and tokens[pos] in PRECEDENCE:
            op = tokens[pos]
            if PRECEDENCE[op] < min_prec:
                break
            pos += 1
            right = parse(PRECEDENCE[op] + 1)
            node = Expr(op, left=node, right=right)
        return node

    result = parse()
    if pos != len(tokens):
        raise ValueError(f"Unexpected token {tokens[pos]!r} in {source}")
    return result


def main() -> None:
    cli = argparse.ArgumentParser()
    cli.add_argument("netlist", type=Path)
    cli.add_argument("output_dir", type=Path)
    args = cli.parse_args()
    text = args.netlist.read_text()

    assign_re = re.compile(r"^\s*assign\s+([^=;]+?)\s*=\s*(.*?)\s*;\s*$", re.M)
    assignments = [(lhs.strip(), rhs.strip()) for lhs, rhs in assign_re.findall(text)]
    logic_assignments = [(lhs, rhs) for lhs, rhs in assignments if not lhs.startswith("arithmetic_result")]
    aliases = [(lhs, rhs) for lhs, rhs in assignments if lhs.startswith("arithmetic_result")]
    if not logic_assignments:
        raise SystemExit("No scalar Boolean assignments found in synthesized netlist")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        "digraph synthesized_netlist {",
        '  graph [rankdir=LR, bgcolor="white", pad="0.3", nodesep="0.30", ranksep="0.70", splines=polyline, fontname="DejaVu Sans", label="Yosys synthesized Boolean netlist — adder_core", labelloc=t, fontsize=20];',
        '  node [fontname="DejaVu Sans", fontsize=10, margin="0.10,0.06"];',
        '  edge [fontname="DejaVu Sans", fontsize=8, color="#43536b", fontcolor="#26364b", arrowsize=0.65];',
        '  note [shape=note, style="filled", fillcolor="#fff7dd", color="#ba963e", fontsize=9, label="Bus alias (no logic): arithmetic_result[4:0] = {carry_out, result[3:0]}"',
        '  ];',
    ]

    inputs = ["acc_in[0]", "acc_in[1]", "acc_in[2]", "acc_in[3]", "adb_in[0]", "adb_in[1]", "adb_in[2]", "adb_in[3]", "carry_in", "sub"]
    outputs = ["result[0]", "result[1]", "result[2]", "result[3]", "carry_out"]
    for name in inputs:
        lines.append(f'  "in:{name}" [shape=oval, style="filled", fillcolor="#e8f1fb", color="#54779e", label="{name}"];')
    for name in outputs:
        lines.append(f'  "out:{name}" [shape=oval, style="filled,bold", fillcolor="#e5f4e7", color="#4f8558", label="{name}"];')

    driver: dict[str, str] = {}
    pending_edges: list[tuple[str, str, str]] = []
    gate_counts: Counter[str] = Counter()
    temp_id = 0
    gate_id = 0

    def wire_source(name: str) -> str:
        if name in inputs:
            return f"in:{name}"
        if name in driver:
            return driver[name]
        raise ValueError(f"Net {name!r} has no parsed driver or input declaration")

    def emit(expr: Expr, dest: str | None = None) -> tuple[str, str]:
        nonlocal gate_id, temp_id
        if expr.op == "wire":
            assert expr.value is not None
            return wire_source(expr.value), expr.value
        gate_id += 1
        node_id = f"gate:{gate_id}"
        if dest is None:
            temp_id += 1
            dest = f"(expr{temp_id})"

        # Fold negation patterns into the same generic gate types used by
        # Yosys' ABC mapping, so the drawing's gate inventory matches `stat`.
        kind = expr.op
        operands: list[Expr]
        if expr.op == "~" and expr.left and expr.left.op in ("^", "|"):
            kind = "XNOR" if expr.left.op == "^" else "NOR"
            assert expr.left.left is not None and expr.left.right is not None
            operands = [expr.left.left, expr.left.right]
        elif expr.op == "~":
            assert expr.left is not None
            kind = "NOT"
            operands = [expr.left]
        elif expr.op in ("&", "|"):
            assert expr.left is not None and expr.right is not None
            operands = [expr.left, expr.right]
            inverted = next((i for i, child in enumerate(operands) if child.op == "~"), None)
            if inverted is not None:
                kind = "ANDNOT" if expr.op == "&" else "ORNOT"
                operands[inverted] = operands[inverted].left  # type: ignore[assignment]
        elif expr.op == "^":
            assert expr.left is not None and expr.right is not None
            operands = [expr.left, expr.right]
        else:
            raise ValueError(f"Unsupported gate expression: {expr.op}")

        gate = GATE_NAMES.get(kind, kind)
        gate_counts[gate] += 1
        lines.append(f'  "{node_id}" [shape=box, style="rounded,filled", fillcolor="#f2edfb", color="#79629d", label="{gate}"];')
        for operand in operands:
            src, signal = emit(operand)
            pending_edges.append((src, node_id, signal))
        driver[dest] = node_id
        return node_id, dest

    parsed = [(lhs, parse_expr(rhs)) for lhs, rhs in logic_assignments]
    # Process assignments in repeated passes so source order is not assumed.
    while parsed:
        progress = False
        for index in range(len(parsed) - 1, -1, -1):
            lhs, expr = parsed[index]
            def dependencies(e: Expr) -> set[str]:
                if e.op == "wire":
                    return {e.value} if e.value else set()
                return dependencies(e.left) | (dependencies(e.right) if e.right else set())
            if dependencies(expr) <= (set(inputs) | set(driver)):
                emit(expr, lhs)
                parsed.pop(index)
                progress = True
        if not progress:
            raise ValueError(f"Unresolved net dependencies: {[lhs for lhs, _ in parsed]}")

    for src, dst, signal in pending_edges:
        lines.append(f'  "{src}" -> "{dst}" [label="{signal}"];')
    for name in outputs:
        if name not in driver:
            raise ValueError(f"Expected output {name!r} has no driver")
        lines.append(f'  "{driver[name]}" -> "out:{name}";')
    lines.append("}")

    dot_file = args.output_dir / "adder_core_yosys.dot"
    svg_file = args.output_dir / "adder_core_yosys.svg"
    png_file = args.output_dir / "adder_core_yosys.png"
    dot_file.write_text("\n".join(lines) + "\n")
    subprocess.run(["dot", "-Tsvg", str(dot_file), "-o", str(svg_file)], check=True)
    subprocess.run(["dot", "-Tpng", "-Gdpi=180", str(dot_file), "-o", str(png_file)], check=True)

    print(f"Assignments parsed: {len(assignments)} ({len(logic_assignments)} logic, {len(aliases)} bus alias)")
    print(f"Logic gates drawn: {sum(gate_counts.values())}")
    for gate, count in sorted(gate_counts.items()):
        print(f"  {gate}: {count}")
    print(f"SVG: {svg_file}")
    print(f"PNG: {png_file}")


if __name__ == "__main__":
    main()
