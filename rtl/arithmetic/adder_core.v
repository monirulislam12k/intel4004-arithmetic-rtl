module adder_core (
input wire [3:0] acc_in,
input wire [3:0] adb_in,
input wire         carry_in,
input wire             sub,
output wire [3:0] result,
output wire        carry_out
);
wire [3:0] operand_b;
wire [4:0] arithmetic_result;
assign operand_b = adb_in ^ {4{sub}};

assign arithmetic_result = 
{1'b0, acc_in} +
{1'b0, operand_b} +
{4'b0000, carry_in};
assign result   =arithmetic_result[3:0];
assign carry_out = arithmetic_result[4];
endmodule
