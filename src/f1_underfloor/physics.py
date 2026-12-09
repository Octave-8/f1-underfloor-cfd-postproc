"""Calculs aérodynamiques et détection de perte d'appui sous effet de sol."""

from __future__ import annotations

from .models import AeroMetrics, RideHeightPoint, SimulationCase, SweepAnalysis


def dynamic_pressure(density_kg_m3: float, velocity_ms: float) -> float:
    """Calcule la pression dynamique q = 0.5 * rho * V^2 en Pascals."""
    if density_kg_m3 <= 0:
        raise ValueError(f"La masse volumique doit être > 0 (reçu {density_kg_m3}).")
    if velocity_ms <= 0:
        raise ValueError(f"La vitesse doit être > 0 (reçu {velocity_ms}).")
    return 0.5 * density_kg_m3 * (velocity_ms ** 2)


def compute_aero_metrics(case: SimulationCase) -> AeroMetrics:
    """Calcule Cz (déportance positive vers le bas), Cx et la finesse Cz/Cx."""
    if case.ref_area_m2 <= 0:
        raise ValueError(f"La surface de référence doit être > 0 (reçu {case.ref_area_m2}).")
    if case.drag_n <= 0:
        raise ValueError(f"La traînée doit être > 0 pour calculer la finesse (reçu {case.drag_n}).")
    if case.ride_height_mm < 0:
        raise ValueError(f"La garde au sol doit être >= 0 (reçu {case.ride_height_mm}).")

    q = dynamic_pressure(case.density_kg_m3, case.velocity_ms)
    q_ref = q * case.ref_area_m2
    cz = case.downforce_n / q_ref
    cx = case.drag_n / q_ref
    return AeroMetrics(
        case_name=case.case_name,
        ride_height_mm=case.ride_height_mm,
        dynamic_pressure_pa=q,
        downforce_n=case.downforce_n,
        drag_n=case.drag_n,
        cz=cz,
        cx=cx,
        efficiency=cz / cx,
    )


def analyze_ride_height_sweep(cases: list[SimulationCase]) -> SweepAnalysis:
    """Analyse une série de simulations triées par hauteur de caisse croissante.

    Dans le régime normal d'effet de sol, réduire la garde au sol h augmente Cz
    (dCz/dh < 0). Lorsqu'un abaissement supplémentaire entraîne une chute de Cz
    (dCz/dh > 0 entre deux hauteurs consécutives en dessous du pic d'appui),
    le diffuseur décroche : c'est un mécanisme déclencheur du marsouinage.
    """
    if not cases:
        raise ValueError("Aucun cas de simulation fourni pour l'analyse.")

    ordered = sorted((compute_aero_metrics(c) for c in cases), key=lambda m: m.ride_height_mm)
    peak_point = max(ordered, key=lambda m: m.cz)
    best_eff_point = max(ordered, key=lambda m: m.efficiency)

    points: list[RideHeightPoint] = []
    stall_heights: list[float] = []

    for idx, current in enumerate(ordered):
        if idx == len(ordered) - 1:
            gradient = None
            stall = False
        else:
            nxt = ordered[idx + 1]
            dh = nxt.ride_height_mm - current.ride_height_mm
            if dh <= 0:
                raise ValueError(
                    f"Hauteurs de caisse en double détectées ({current.ride_height_mm} mm)."
                )
            # Pente locale vers le point immédiatement plus haut :
            # si gradient > 0, cela signifie qu'en descendant de nxt vers current, Cz a chuté.
            gradient = (nxt.cz - current.cz) / dh
            stall = gradient > 0 and current.ride_height_mm < peak_point.ride_height_mm
            if stall:
                stall_heights.append(current.ride_height_mm)

        points.append(
            RideHeightPoint(
                metrics=current,
                dcz_dh_per_mm=gradient,
                stall_suspected=stall,
            )
        )

    return SweepAnalysis(
        points=tuple(points),
        peak_downforce_height_mm=peak_point.ride_height_mm,
        peak_cz=peak_point.cz,
        best_efficiency_height_mm=best_eff_point.ride_height_mm,
        best_efficiency=best_eff_point.efficiency,
        stall_heights_mm=tuple(stall_heights),
    )
