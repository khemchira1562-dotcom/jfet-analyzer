"""CLI for the Lab 05 JFET analyzer.

Step 5 implements ONLY the transfer part. Self-bias is added in Step 6.
Run from the repository root, e.g.:

    py src/main.py transfer --idss 8 --vp -4 --vgs 0
    py src/main.py curve --idss 8 --vp -4 --step 0.1 --out outputs/transfer_curve.png
"""

from __future__ import annotations

import argparse
from pathlib import Path

from jfet_model import (
    generate_transfer_curve,
    plot_transfer_curve,
    shockley_id_mA,
)


def _cmd_transfer(args: argparse.Namespace) -> int:
    result = shockley_id_mA(args.idss, args.vp, args.vgs)
    print(
        f"IDSS={args.idss:g} mA | VP={args.vp:g} V | VGS={args.vgs:g} V"
    )
    print(
        f"ID={result.id_mA:.4f} mA | status={result.status}"
    )
    print(f"note: {result.message}")
    return 0 if result.status != "invalid" else 2


def _cmd_curve(args: argparse.Namespace) -> int:
    points = generate_transfer_curve(args.idss, args.vp, args.step)
    mark = args.vp / 2.0  # for 8 mA / -4 V this is the J3 point (-2 V, 2 mA)
    out = plot_transfer_curve(
        points,
        args.out,
        idss_mA=args.idss,
        vp_V=args.vp,
        mark_vgs_V=mark,
    )
    print(f"points={len(points)} | VGS {points[0].vgs_V:g}..{points[-1].vgs_V:g} V")
    print(f"ID at VGS=0: {points[-1].id_mA:.4f} mA")
    sample = shockley_id_mA(args.idss, args.vp, mark)
    print(f"sample at VGS={mark:g} V: ID={sample.id_mA:.4f} mA ({sample.status})")
    print(f"saved: {out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Lab 05 JFET transfer analyzer (Step 5)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_transfer = sub.add_parser("transfer", help="calculate one Shockley ID value")
    p_transfer.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    p_transfer.add_argument("--vp", type=float, required=True, help="VP in V (must be < 0)")
    p_transfer.add_argument("--vgs", type=float, required=True, help="VGS in V")
    p_transfer.set_defaults(func=_cmd_transfer)

    p_curve = sub.add_parser("curve", help="sample and plot the transfer curve")
    p_curve.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    p_curve.add_argument("--vp", type=float, required=True, help="VP in V (must be < 0)")
    p_curve.add_argument("--step", type=float, default=0.1, help="VGS step in V")
    p_curve.add_argument(
        "--out",
        type=Path,
        default=Path("outputs/transfer_curve.png"),
        help="output PNG path",
    )
    p_curve.set_defaults(func=_cmd_curve)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        return args.func(args)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
