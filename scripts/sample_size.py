#!/usr/bin/env python3
"""How many visitors an A/B test needs, and how long that takes.

  python3 sample_size.py --baseline 0.03 --lift 0.2 --monthly-visitors 12000

Two-sided two-proportion z-test, 5% significance, 80% power, unless changed.
"""
import argparse
import math
from statistics import NormalDist


def per_arm(baseline, lift, alpha=0.05, power=0.8):
    p1, p2 = baseline, baseline * (1 + lift)
    if not 0 < p1 < 1 or not 0 < p2 < 1 or lift == 0:
        raise ValueError("baseline and baseline x (1 + lift) must sit between 0 and 1, and lift cannot be 0")
    z = NormalDist().inv_cdf
    mid = (p1 + p2) / 2
    top = z(1 - alpha / 2) * math.sqrt(2 * mid * (1 - mid)) + z(power) * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return math.ceil((top / (p2 - p1)) ** 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--baseline", type=float, required=True, help="current rate, 0.03 for 3%%")
    ap.add_argument("--lift", type=float, nargs="+", default=[0.2, 0.5, 1.0], help="relative lift, 0.2 for +20%%")
    ap.add_argument("--monthly-visitors", type=int)
    ap.add_argument("--arms", type=int, default=2)
    args = ap.parse_args()
    for lift in args.lift:
        try:
            n = per_arm(args.baseline, lift)
        except ValueError as err:
            ap.error(str(err))
        line = f"{args.baseline:.2%} to {args.baseline * (1 + lift):.2%} (+{lift:.0%}): {n:,} per variant, {n * args.arms:,} in total"
        if args.monthly_visitors:
            weeks = n * args.arms / args.monthly_visitors * 52 / 12
            if weeks < 2:
                line += ", under 2 weeks (still run 2 whole weeks)"
            else:
                line += f", {weeks:.1f} weeks" + (" (over the 8-week limit)" if weeks > 8 else "")
        print(line)


if __name__ == "__main__":
    main()
