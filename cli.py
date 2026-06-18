#!/usr/bin/env python3
"""Command-line interface for debtkit.

Provide debts as name:balance:apr:minimum (apr as a percent), and an optional
extra monthly payment:

    python cli.py --extra 200 \
        Card_A:5000:19.99:100 Card_B:1200:24.99:35 Loan:8000:7.5:150

    python cli.py --csv debts.csv --extra 300
"""
import argparse
import csv

from debtkit import Debt, compare


def _parse_arg(spec: str) -> Debt:
    parts = spec.split(":")
    if len(parts) != 4:
        raise SystemExit(f"bad debt spec {spec!r}; use name:balance:apr:minimum")
    name, bal, apr, mn = parts
    return Debt(name=name, balance=float(bal), apr=float(apr) / 100.0, minimum=float(mn))


def _read_csv(path: str):
    debts = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            debts.append(Debt(
                name=row["name"].strip(),
                balance=float(row["balance"]),
                apr=float(row["apr"]) / 100.0,
                minimum=float(row["minimum"]),
            ))
    return debts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Debt snowball/avalanche planner.")
    parser.add_argument("debts", nargs="*", help="name:balance:apr%:minimum")
    parser.add_argument("--csv", help="CSV with columns name,balance,apr,minimum")
    parser.add_argument("--extra", type=float, default=0.0, help="extra $/month")
    args = parser.parse_args(argv)

    debts = _read_csv(args.csv) if args.csv else [_parse_arg(s) for s in args.debts]
    if not debts:
        parser.error("provide debts inline or via --csv")

    results = compare(debts, args.extra)
    total_balance = sum(d.balance for d in debts)
    print(f"{len(debts)} debts, ${total_balance:,.2f} total, "
          f"${args.extra:,.0f}/mo extra\n")
    for strat, r in results.items():
        years = r.months / 12
        print(f"{strat.title():<10}  {r.months:>3} months ({years:.1f} yrs)  "
              f"interest ${r.total_interest:>10,.2f}  order: {' -> '.join(r.order)}")

    snow, aval = results["snowball"], results["avalanche"]
    saved = snow.total_interest - aval.total_interest
    if abs(saved) >= 0.01:
        better = "Avalanche" if saved > 0 else "Snowball"
        print(f"\n{better} saves ${abs(saved):,.2f} in interest.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
