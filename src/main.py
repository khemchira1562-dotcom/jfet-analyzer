"""CLI for the Lab 05 JFET analyzer.

Step 5 = transfer part; Step 6 = self-bias solver.
Run from the repository root, e.g.:

    py src/main.py transfer --idss 8 --vp -4 --vgs 0
    py src/main.py curve --idss 8 --vp -4 --step 0.1 --out outputs/transfer_curve.png
    py src/main.py bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
"""

from __future__ import annotations

import argparse
from pathlib import Path

from jfet_model import (
    generate_transfer_curve,
    plot_transfer_curve,
    shockley_id_mA,
)
from self_bias import solve_self_bias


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


def _cmd_bias(args: argparse.Namespace) -> int:
    result = solve_self_bias(args.vdd, args.rd, args.rs, args.idss, args.vp)

    print(
        f"VDD={args.vdd:g} V | RD={args.rd:g} kOhm | RS={args.rs:g} kOhm | "
        f"IDSS={args.idss:g} mA | VP={args.vp:g} V"
    )
    if result.roots_mA:
        roots = ", ".join(f"{value:.4f}" for value in result.roots_mA)
        print(f"quadratic roots (mA): {roots}")
    print(
        f"IDQ={result.idq_mA:.4f} mA | VGSQ={result.vgsq_V:.4f} V | "
        f"VDSQ={result.vdsq_V:.4f} V"
    )
    print(f"status={result.status}")
    if result.warning:
        print(f"WARNING: {result.warning}")
        print("Do NOT report this as a reliable Q-point.")
    else:
        print("note: VDS >= VGS-VP; saturation model applicable.")

    points = generate_transfer_curve(args.idss, args.vp, 0.1)
    out = plot_transfer_curve(
        points,
        args.out,
        idss_mA=args.idss,
        vp_V=args.vp,
        load_rs_kohm=args.rs,
        q_point=(result.vgsq_V, result.idq_mA)
        if result.status == "saturation-valid"
        else None,
    )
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

    p_bias = sub.add_parser("bias", help="solve DC self-bias Q-point and region")
    p_bias.add_argument("--vdd", type=float, required=True, help="VDD in V")
    p_bias.add_argument("--rd", type=float, required=True, help="RD in kOhm")
    p_bias.add_argument("--rs", type=float, required=True, help="RS in kOhm")
    p_bias.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    p_bias.add_argument("--vp", type=float, required=True, help="VP in V (must be < 0)")
    p_bias.add_argument(
        "--out",
        type=Path,
        default=Path("outputs/transfer_curve.png"),
        help="output PNG path (transfer + load line + Q-point)",
    )
    p_bias.set_defaults(func=_cmd_bias)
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
