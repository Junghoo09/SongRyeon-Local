// One signed product per valid clock. Assert first with the first valid input.
// 25 bits cover 768 * (-128) * (-128). External control bounds each dot.
module mac #(parameter B=8, parameter A=25)(
    input wire clk, rst, valid, first,
    input wire signed [B-1:0] x, y,
    output reg signed [A-1:0] acc
);
    wire signed [2*B-1:0] prod = x * y;
    wire signed [A-1:0] ext = {{(A-2*B){prod[2*B-1]}},prod};
    always @(posedge clk)
        if (rst) acc <= 0;
        else if (valid) acc <= (first ? {A{1'b0}} : acc) + ext;
endmodule
