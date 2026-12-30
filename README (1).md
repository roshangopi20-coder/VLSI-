# Digital Controller (Simulated): Logic Specification

VLSI Design Internship, Task 01: Specify logic. This is a fictional practice case using synthetic data.

## Specification

| Signal | Direction | Meaning |
|---|---|---|
| clk | input | Clock, rising edge active (assumed; not in the data) |
| reset | input | Active-high, synchronous; forces Q to 0 |
| enable | input | Active-high; when 0, Q becomes 0 |
| input_a, input_b | input | Data bits |
| q | output | Registered output (`expected_output` in the data) |

`Q(next) = ~reset & enable & input_a & input_b`

Priority: reset, then enable, then data. Full table: [outputs/truth-table.md](outputs/truth-table.md).

## Assumptions and decisions

The practice data gives input and output values only. Everything about timing is a design choice.

1. **Clocked output.** Q updates on the rising edge of `clk`.
2. **Synchronous, active-high reset.** It takes effect at a rising edge, so the clock must be running.
3. **Disable clears.** `enable=0` gives 0 rather than holding the previous value. Every `enable=0` row expects 0, and the table has no previous-state column.
4. **Power-up.** Q is unknown until the first rising edge; apply reset for at least one edge.
5. **Stable inputs.** Inputs are assumed to meet setup and hold time around the edge.
6. **No silent repair.** Missing or non-binary values are rejected.

## Reproduce

Tested with Python 3.13.18, standard library only. Run from the repository root:

```
python3 scripts/run_validation.py
```

Verilog simulation (needs Icarus Verilog):

```
iverilog -g2012 -o sim.out rtl/controller.v tb/tb_controller.v
vvp sim.out
```

## Workflow: original to output

1. `data/` holds the supplied CSV files, unchanged.
2. `scripts/controller.py` checks each row and computes Q.
3. `scripts/run_validation.py` writes `outputs/`.
4. `tests/inputs/` holds two synthetic bad-input files made for T02 and T03.

## Validation

Results: [outputs/validation-results.csv](outputs/validation-results.csv). Logs: `outputs/evidence/`.
`data/validation-template.csv` is the blank original. T04 is an added test.
Test IDs T01 to T04 are separate from the data's case_id values.

## Limitations

- The recorded results come from the **Python model**. The Verilog and testbench have **not been run yet**.
- The GitHub Actions workflow is meant to run the simulation on push; it has not been run either.
- No synthesis, timing analysis or hardware test was done.
- The model ignores setup/hold violations, metastability and unknown (X) values.
