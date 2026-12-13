`timescale 1ns/1ps

module adder_core_tb;

reg [3:0] acc_in;
reg [3:0] adb_in;
reg        carry_in;
reg         sub;

wire [3:0] result;
wire        carry_out;
reg [4:0] expected;
integer a, b, c, s;
integer tests_run;

adder_core dut (
.acc_in(acc_in),
.adb_in(adb_in),
.carry_in(carry_in),
.sub(sub),
.result(result),
.carry_out(carry_out)
);
initial begin
tests_run = 0;

for (s = 0; s < 2; s = s + 1) begin
    for (a = 0; a < 16; a = a + 1) begin
        for (b = 0; b < 16; b = b + 1) begin
            for (c = 0; c < 2; c = c + 1) begin
                acc_in = a;
                adb_in = b;
                carry_in = c;
                sub = s;

                #1;
                if (s == 0)
                    expected = a + b + c;
                else
                    expected = a + (15 - b) + c;

                tests_run = tests_run + 1;
                if ({carry_out, result} !== expected) begin
                    $display("FAIL: arithmetic result mismatch");
                    $display("Test %0d of 1024", tests_run);
                    $display("A=%0d B=%0d C=%0d SUB=%0d", a, b, c, s);
                    $display("DUT output = %b", {carry_out, result});
                    $display("Expected   = %b", expected);
                    $display("Operand B  = %b", dut.operand_b);
                    $fatal(1, "Simulation aborted on arithmetic mismatch.");
                end
            end
        end
    end
end

if (tests_run != 1024)
    $fatal(1, "FAIL: Expected 1024 test cases, ran %0d.", tests_run);

$display("PASS: All %0d test cases passed.", tests_run);
$finish;
end
endmodule
