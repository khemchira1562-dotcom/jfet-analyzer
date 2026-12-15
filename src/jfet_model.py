"""N-channel JFET DC transfer model (Shockley).

Unit system used everywhere in this project: mA, V, kOhm.
Scope: DC transfer characteristic only. Self-bias solver is Step 6.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import matplotlib

matplotlib.use("Agg")  # save PNG without opening a GUI window
import matplotlib.pyplot as plt


@dataclass(frozen=True)
class TransferResult:
    """Result of one Shockley calculation."""

    id_mA: float
    status: str  # valid | cutoff | invalid
    message: str


@dataclass(frozen=True)
class TransferPoint:
    """One sampled point on the transfer curve."""

    vgs_V: float
    id_mA: float
    status: str


def _as_float(name: str, value: object) -> float:
    """Convert to float while rejecting bool and non-numeric input."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number, got {value!r} ({type(value).__name__})")
    return float(value)


def validate_transfer_inputs(
    idss_mA: float,
    vp_V: float,
    vgs_V: float | None = None,
) -> None:
    """Validate transfer inputs. Raises ValueError with a clear reason."""
    idss = _as_float("IDSS", idss_mA)
    vp = _as_float("VP", vp_V)
    if idss <= 0:
        raise ValueError(f"IDSS must be > 0 mA, got {idss}")
    if vp >= 0:
        raise ValueError(f"VP must be < 0 V for an N-channel JFET, got {vp}")
    if vgs_V is not None:
        _as_float("VGS", vgs_V)


def shockley_id_mA(idss_mA: float, vp_V: float, vgs_V: float) -> TransferResult:
    """Compute ID using Shockley only inside VP <= VGS <= 0."""
    validate_transfer_inputs(idss_mA, vp_V, vgs_V)
    idss = float(idss_mA)
    vp = float(vp_V)
    vgs = float(vgs_V)

    if vgs > 0:
        return TransferResult(
            0.0,
            "invalid",
            "VGS > 0 V is outside Lab 5 scope; Shockley quadratic was NOT applied.",
        )
    if vgs <= vp:
        return TransferResult(
            0.0,
            "cutoff",
            "VGS <= VP: JFET is at cutoff, ID is approximately 0 mA.",
        )

    id_mA = idss * (1.0 - vgs / vp) ** 2
    return TransferResult(
        id_mA,
        "valid",
        "Shockley applied inside VP <= VGS <= 0.",
    )


def generate_transfer_curve(
    idss_mA: float,
    vp_V: float,
    step_V: float = 0.1,
) -> list[TransferPoint]:
    """Sample VP..0 V inclusive using a loop (no curve is hard-coded)."""
    validate_transfer_inputs(idss_mA, vp_V)
    step = _as_float("step_V", step_V)
    if step <= 0:
        raise ValueError(f"step_V must be > 0 V, got {step}")

    vp = float(vp_V)
    steps = int(round(-vp / step))
    if steps < 1:
        raise ValueError("step_V is too large to produce at least two samples")

    points: list[TransferPoint] = []
    for i in range(steps + 1):
        vgs = 0.0 if i == steps else round(vp + i * step, 10)
        result = shockley_id_mA(idss_mA, vp, vgs)
        points.append(TransferPoint(vgs, result.id_mA, result.status))
    return points


def plot_transfer_curve(
    points: Sequence[TransferPoint],
    out_path: str | Path,
    *,
    idss_mA: float,
    vp_V: float,
    mark_vgs_V: float | None = None,
    load_rs_kohm: float | None = None,
    q_point: tuple[float, float] | None = None,
) -> Path:
    """Save ID (mA) vs VGS (V) with units on both axes."""
    if not points:
        raise ValueError("No transfer points to plot")

    xs = [p.vgs_V for p in points]
    ys = [p.id_mA for p in points]

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.plot(xs, ys, color="#0f766e", linewidth=2.2, label="Shockley ID(VGS)")
    ax.fill_between(xs, ys, alpha=0.12, color="#0f766e")

    if mark_vgs_V is not None:
        marked = shockley_id_mA(idss_mA, vp_V, mark_vgs_V)
        ax.scatter(
            [mark_vgs_V],
            [marked.id_mA],
            color="#c2410c",
            zorder=5,
            s=55,
            label=f"sample point ({mark_vgs_V:g} V, {marked.id_mA:.2f} mA)",
        )

    if load_rs_kohm is not None:
        if load_rs_kohm <= 0:
            raise ValueError("load_rs_kohm must be > 0 kOhm")
        load_y = [-vgs / load_rs_kohm for vgs in xs]
        ax.plot(
            xs,
            load_y,
            color="#1d4ed8",
            linestyle="--",
            linewidth=2,
            label=f"self-bias load ID = -VGS/RS (RS={load_rs_kohm:g} kOhm)",
        )

    if q_point is not None:
        q_vgs, q_id = q_point
        ax.scatter(
            [q_vgs],
            [q_id],
            color="#b91c1c",
            edgecolor="white",
            linewidth=1.2,
            zorder=6,
            s=90,
            label=f"Q-point ({q_vgs:g} V, {q_id:.2f} mA)",
        )

    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_title("N-channel JFET DC Transfer Characteristic (Shockley)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="best")
    fig.tight_layout()

    destination = Path(out_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, dpi=150)
    plt.close(fig)
    return destination
