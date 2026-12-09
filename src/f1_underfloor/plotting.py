"""Tracé des courbes aérodynamiques en fonction de la garde au sol."""

from pathlib import Path

from .models import SweepAnalysis


def plot_ride_height_sweep(analysis: SweepAnalysis, output_path: Path) -> Path:
    """Génère une figure à deux sous-graphiques (Cz/Cx et finesse vs garde au sol)."""
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise ImportError(
            "matplotlib est requis pour tracer les graphiques (pip install matplotlib)."
        ) from exc

    heights = [p.metrics.ride_height_mm for p in analysis.points]
    cz_vals = [p.metrics.cz for p in analysis.points]
    cx_vals = [p.metrics.cx for p in analysis.points]
    eff_vals = [p.metrics.efficiency for p in analysis.points]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 6.5), sharex=True)

    ax1.plot(heights, cz_vals, marker="o", linewidth=2, color="#1f4e79", label="Cz (déportance)")
    ax1_drag = ax1.twinx()
    ax1_drag.plot(
        heights,
        cx_vals,
        marker="s",
        linestyle="--",
        linewidth=1.8,
        color="#c55a11",
        label="Cx (traînée)",
    )
    ax1.axvline(
        analysis.peak_downforce_height_mm,
        color="#2e75b6",
        linestyle=":",
        label=f"Pic d'appui ({analysis.peak_downforce_height_mm:.1f} mm)",
    )
    if analysis.stall_heights_mm:
        ax1.axvspan(
            min(analysis.stall_heights_mm),
            analysis.peak_downforce_height_mm,
            color="#f4cccc",
            alpha=0.45,
            label="Zone de perte d'appui (marsouinage)",
        )

    ax1.set_ylabel("Cz [-]")
    ax1_drag.set_ylabel("Cx [-]")
    ax1.set_title("Sensibilité aérodynamique du fond plat en fonction de la garde au sol")
    ax1.grid(True, alpha=0.3)

    lines_1, labels_1 = ax1.get_legend_handles_labels()
    lines_2, labels_2 = ax1_drag.get_legend_handles_labels()
    ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc="best", fontsize=8.5)

    ax2.plot(heights, eff_vals, marker="^", linewidth=2, color="#38761d", label="Finesse (Cz / Cx)")
    ax2.axvline(
        analysis.best_efficiency_height_mm,
        color="#38761d",
        linestyle=":",
        label=f"Finesse max ({analysis.best_efficiency_height_mm:.1f} mm)",
    )
    ax2.set_xlabel("Garde au sol h [mm]")
    ax2.set_ylabel("Finesse Cz/Cx [-]")
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc="best", fontsize=8.5)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path
