"""Run the validation cases, write evidence logs and the truth table.

Run from the repository root: python3 scripts/run_validation.py
"""
import csv
import itertools
import subprocess
import sys
from pathlib import Path

from controller import load, evaluate, next_q

OUT = Path("outputs")
EV = OUT / "evidence"


def run(path, log):
    p = subprocess.run([sys.executable, "scripts/controller.py", path],
                       capture_output=True, text=True)
    text = f"$ python3 scripts/controller.py {path}\n{p.stdout}{p.stderr}exit code: {p.returncode}\n"
    (EV / log).write_text(text)
    return p.returncode, p.stdout.strip().splitlines()[-1]


def clocked_check():
    """Edge-by-edge run: reset must act only at a clock edge."""
    q, lines, ok = 0, [], True
    # (event, reset, enable, a, b, expected q after the event)
    steps = [("edge", 1, 0, 0, 0, 0), ("edge", 0, 1, 1, 1, 1),
             ("no edge", 1, 1, 1, 1, 1), ("edge", 1, 1, 1, 1, 0),
             ("edge", 0, 1, 1, 1, 1), ("edge", 0, 0, 1, 1, 0)]
    for event, r, e, a, b, exp in steps:
        if event == "edge":
            q = next_q(r, e, a, b)
        ok &= q == exp
        lines.append(f"{event:<8} reset={r} enable={e} a={a} b={b} expected_q={exp} observed_q={q}")
    (EV / "T04_clock_reset.log").write_text("\n".join(lines) + f"\nresult: {'PASS' if ok else 'FAIL'}\n")
    return ok


def main():
    EV.mkdir(parents=True, exist_ok=True)
    rows = evaluate(load("data/practice-data.csv"))
    combos = {(r["reset"], r["enable"], r["input_a"], r["input_b"]) for r in rows}
    complete = len(rows) == 16 and combos == set(itertools.product((0, 1), repeat=4))

    table = ["# Truth table", "",
             "`Q(next)` is the output after the next rising edge of `clk`.", "",
             "| case_id | reset | enable | input_a | input_b | Q(next) |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        table.append(f"| {r['case_id']} | {r['reset']} | {r['enable']} | {r['input_a']} | "
                     f"{r['input_b']} | {r['observed_output']} |")
    table += ["", "Minimised equation: `Q(next) = ~reset & enable & input_a & input_b`"]
    (OUT / "truth-table.md").write_text("\n".join(table) + "\n")
    with open(OUT / "truth-table.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    results = []
    code, last = run("data/practice-data.csv", "T01_normal.log")
    results.append(("T01", "Normal input", "16/16 rows match and all 16 combinations present",
                    f"{last}; all combinations present={complete}",
                    code == 0 and complete and last == "16/16 rows match", "T01_normal.log"))
    for tid, name, src, log, exp in [
        ("T02", "Missing or empty input", "tests/inputs/missing-input.csv",
         "T02_missing.log", "REJECTED: line 2: input_a is missing"),
        ("T03", "Constraint violation", "tests/inputs/constraint-violation.csv",
         "T03_constraint.log", "REJECTED: line 2: enable='2' is not 0 or 1")]:
        code, last = run(src, log)
        results.append((tid, name, exp, last, code == 2 and last == exp, log))
    ok = clocked_check()
    results.append(("T04", "Clock and reset timing", "Q changes only on a rising edge",
                    "Q matched at all 6 steps" if ok else "Q mismatch", ok, "T04_clock_reset.log"))

    with open(OUT / "validation-results.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
        for tid, name, exp, obs, ok_, log in results:
            w.writerow([tid, name, exp, obs, "PASS" if ok_ else "FAIL", f"outputs/evidence/{log}"])
            print(tid, "PASS" if ok_ else "FAIL", obs)
    return 0 if all(r[4] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
