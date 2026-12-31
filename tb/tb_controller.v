`timescale 1ns/1ps
// Exhaustive check of all 16 input combinations plus reset timing.
module tb_controller;
    reg clk = 0, reset = 1, enable = 0, input_a = 0, input_b = 0;
    wire q;
    integer i, errors = 0;
    reg expected;

    controller dut (.clk(clk), .reset(reset), .enable(enable),
                    .input_a(input_a), .input_b(input_b), .q(q));

    always #5 clk = ~clk;

    initial begin
        for (i = 0; i < 16; i = i + 1) begin
            @(negedge clk);
            {reset, enable, input_a, input_b} = i[3:0];
            expected = (i == 7);   // reset=0, enable=1, a=1, b=1
            @(posedge clk); #1;
            $display("reset=%b enable=%b a=%b b=%b q=%b expected=%b",
                     reset, enable, input_a, input_b, q, expected);
            if (q !== expected) errors = errors + 1;
        end

        // Set q, then assert reset between edges: q must hold until the edge.
        @(negedge clk); {reset, enable, input_a, input_b} = 4'b0111;
        @(posedge clk); #1; if (q !== 1'b1) errors = errors + 1;
        @(negedge clk); reset = 1; #1; if (q !== 1'b1) errors = errors + 1;
        @(posedge clk); #1; if (q !== 1'b0) errors = errors + 1;

        if (errors == 0) $display("RESULT: PASS");
        else $display("RESULT: FAIL (%0d errors)", errors);
        if (errors != 0) $fatal(1);
        $finish;
    end
endmodule
