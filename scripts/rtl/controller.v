// Simulated digital controller: registered output, synchronous active-high reset.
module controller (
    input  wire clk,
    input  wire reset,
    input  wire enable,
    input  wire input_a,
    input  wire input_b,
    output reg  q
);
    always @(posedge clk) begin
        if (reset)
            q <= 1'b0;
        else
            q <= enable & input_a & input_b;
    end
endmodule
