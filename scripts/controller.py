"""Reference model and input checker for the simulated digital controller.

Standard library only. Usage: python3 scripts/controller.py [input.csv]
"""
import csv
import sys

FIELDS = ["case_id", "reset", "enable", "input_a", "input_b", "expected_output"]


class InputError(ValueError):
    pass


def next_q(reset, enable, a, b):
    """Value the output register takes at the next rising clock edge."""
    if reset:
        return 0
    return enable & a & b


def load(path):
    """Read and validate a case file. Bad values are rejected, never filled in."""
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise InputError(f"header must be {','.join(FIELDS)}")
        rows, seen = [], set()
        for line, row in enumerate(reader, start=2):
            if None in row:
                raise InputError(f"line {line}: too many columns")
            case = (row["case_id"] or "").strip()
            if not case:
                raise InputError(f"line {line}: case_id is missing")
            if case in seen:
                raise InputError(f"line {line}: duplicate case_id {case}")
            seen.add(case)
            for name in FIELDS[1:]:
                value = (row[name] or "").strip()
                if not value:
                    raise InputError(f"line {line}: {name} is missing")
                if value not in ("0", "1"):
                    raise InputError(f"line {line}: {name}={value!r} is not 0 or 1")
                row[name] = int(value)
            row["case_id"] = case
            rows.append(row)
    if not rows:
        raise InputError("file has no data rows")
    return rows


def evaluate(rows):
    for r in rows:
        r["observed_output"] = next_q(r["reset"], r["enable"], r["input_a"], r["input_b"])
        r["match"] = "PASS" if r["observed_output"] == r["expected_output"] else "FAIL"
    return rows


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "data/practice-data.csv"
    try:
        rows = evaluate(load(path))
    except (InputError, OSError) as e:
        print(f"REJECTED: {e}")
        return 2
    print("case_id reset enable a b | expected observed result")
    for r in rows:
        print(f"{r['case_id']:<7} {r['reset']:^5} {r['enable']:^6} {r['input_a']} {r['input_b']} | "
              f"{r['expected_output']:^8} {r['observed_output']:^8} {r['match']}")
    passed = sum(r["match"] == "PASS" for r in rows)
    print(f"{passed}/{len(rows)} rows match")
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
