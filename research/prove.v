module prove #(parameter B=8,A=25)(input clk,rst,valid,first,input signed [B-1:0] x,y,output ok);
    wire signed [A-1:0] acc;
    mac #(.B(B),.A(A)) dut(clk,rst,valid,first,x,y,acc);
    reg signed [A-1:0] expected;
    wire signed [31:0] xx = x, yy = y;
    always @(posedge clk)
        expected <= rst ? 0 : !valid ? acc : first ? xx*yy : acc+xx*yy;
    assign ok = acc == expected;
endmodule
