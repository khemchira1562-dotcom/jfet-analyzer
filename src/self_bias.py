"""N-channel JFET DC self-bias Q-point solver (Step 6).

Unit system: mA, V, kOhm. Gate is grounded and IG ~ 0, so VGS = -ID*RS.
The physical root is selected by VP <= VGS <= 0. Saturation is checked with
VDS >= VGS - VP; failing that is a WARNING, never a confident Q-point.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from jfet_model import _as_float, validate_transfer_inputs


@dataclass(frozen=True)
class SelfBiasResult:
    """Structured self-bias result with units and operating status."""

    idq_mA: float
    vgsq_V: float
    vdsq_V: float
    status: str  # saturation-valid | model-not-applicable | no-physical-root
    warning: str
    roots_mA: tuple[float, ...]


def check_saturation(vgs_V: float, vds_V: float, vp_V: float) -> tuple[bool, str]:
    """Return (ok, message) for the N-JFET saturation assumption."""
    threshold = vgs_V - vp_V
    ok = vds_V >= threshold - 1e-9
    if ok:
        return True, f"VDS {vds_V:.2f} V >= VGS-VP {threshold:.2f} V"
    return False, (
        f"VDS {vds_V:.2f} V < VGS-VP {threshold:.2f} V: "
        "Warning / Model not applicable"
    )


def _validate_bias_inputs(
    vdd_V: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_mA: float,
    vp_V: float,
) -> None:
    validate_transfer_inputs(idss_mA, vp_V)
    vdd = _as_float("VDD", vdd_V)
    rd = _as_float("RD", rd_kohm)
    rs = _as_float("RS", rs_kohm)
    if vdd <= 0:
        raise ValueError(f"VDD must be > 0 V, got {vdd}")
    if rd < 0:
        raise ValueError(f"RD must be >= 0 kOhm, got {rd}")
    if rs <= 0:
        raise ValueError(f"RS must be > 0 kOhm, got {rs}")


def solve_self_bias(
    vdd_V: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_mA: float,
    vp_V: float,
) -> SelfBiasResult:
    """Solve Shockley together with VGS = -ID*RS and select the physical root."""
    _validate_bias_inputs(vdd_V, rd_kohm, rs_kohm, idss_mA, vp_V)

    vdd = float(vdd_V)
    rd = float(rd_kohm)
    rs = float(rs_kohm)
    idss = float(idss_mA)
    vp = float(vp_V)

    # ID = IDSS * (1 + ID*RS/VP)^2  ->
    # a*ID^2 + b*ID + c = 0
    a = idss * rs * rs / (vp * vp)
    b = 2.0 * idss * rs / vp - 1.0
    c = idss
    discriminant = b * b - 4.0 * a * c
    if discriminant < 0:
        return SelfBiasResult(
            0.0,
            0.0,
            vdd,
            "no-physical-root",
            "No real root from Shockley + self-bias equations.",
            (),
        )

    root = math.sqrt(discriminant)
    roots = sorted(((-b + root) / (2.0 * a), (-b - root) / (2.0 * a)))

    physical: list[float] = []
    for current_mA in roots:
        vgs = -current_mA * rs
        if current_mA > 0 and vp <= vgs <= 0:
            physical.append(current_mA)
    if not physical:
        return SelfBiasResult(
            0.0,
            0.0,
            vdd,
            "no-physical-root",
            "No root with VP <= VGS <= 0 (physical range). Quadratic roots were rejected.",
            tuple(roots),
        )

    # roots multiply to (VP/RS)^2, so the smaller positive root is the one
    # inside VP <= VGS <= 0 (the other lies beyond cutoff).
    idq = physical[0]
    vgsq = -idq * rs
    vdsq = vdd - idq * (rd + rs)
    sat_ok, sat_msg = check_saturation(vgsq, vdsq, vp)

    status = "saturation-valid" if sat_ok else "model-not-applicable"
    warning = sat_msg if not sat_ok else ""
    return SelfBiasResult(idq, vgsq, vdsq, status, warning, tuple(roots))
