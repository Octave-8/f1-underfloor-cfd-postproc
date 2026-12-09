"""Interface en ligne de commande pour le post-traitement du balayage en garde au sol."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .models import SweepAnalysis
from .parsers import load_csv_cases
from .physics import analyze_ride_height_sweep


def format_report(analysis: SweepAnalysis) -> str:
    """Formate un tableau texte lisible de l'analyse aérodynamique."""
    lines = [
        "=== Synthèse aérodynamique — Balayage en garde au sol ===",
        f"Pic de déportance : Cz = {analysis.peak_cz:.3f} à h = {analysis.peak_downforce_height_mm:.1f} mm",
        f"Finesse maximale  : Cz/Cx = {analysis.best_efficiency:.2f} à h = {analysis.best_efficiency_height_mm:.1f} mm",
    ]
    if analysis.stall_heights_mm:
        heights_str = ", ".join(f"{h:.1f} mm" for h in analysis.stall_heights_mm)
        lines.append(f"Alerte décrochage / marsouinage potentiel pour h <= {heights_str}")
    else:
        lines.append("Aucune inversion de pente (décrochage) détectée sur la plage testée.")

    lines.append("")
    lines.append(f"{'Cas':<16} {'h [mm]':>8} {'Fz [N]':>9} {'Fx [N]':>9} {'Cz':>7} {'Cx':>7} {'Cz/Cx':>7} {'Note'}")
    lines.append("-" * 78)
    for point in analysis.points:
        m = point.metrics
        note = "PERTE D'APPUI" if point.stall_suspected else ""
        lines.append(
            f"{m.case_name:<16} {m.ride_height_mm:>8.1f} {m.downforce_n:>9.1f} "
            f"{m.drag_n:>9.1f} {m.cz:>7.3f} {m.cx:>7.3f} {m.efficiency:>7.2f} {note}"
        )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="f1-underfloor",
        description="Post-traitement de cas CFD pour l'étude d'un fond plat de Formule 1.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    analyze_cmd = sub.add_parser("analyze", help="Analyser un fichier CSV de balayage en garde au sol.")
    analyze_cmd.add_argument("csv_path", type=Path, help="Chemin vers le CSV de résultats.")
    analyze_cmd.add_argument("--out", type=Path, default=None, help="Chemin PNG pour tracer les courbes.")
    analyze_cmd.add_argument("--json", type=Path, default=None, help="Chemin JSON pour exporter la synthèse.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "analyze":
        cases = load_csv_cases(args.csv_path)
        analysis = analyze_ride_height_sweep(cases)
        print(format_report(analysis))

        if args.json is not None:
            args.json.parent.mkdir(parents=True, exist_ok=True)
            args.json.write_text(json.dumps(asdict(analysis), indent=2, ensure_ascii=False), encoding="utf-8")

        if args.out is not None:
            from .plotting import plot_ride_height_sweep

            plot_ride_height_sweep(analysis, args.out)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
