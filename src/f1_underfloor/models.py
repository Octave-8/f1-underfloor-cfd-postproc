"""Structures de données pour les cas de simulation et les résultats aérodynamiques."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationCase:
    """Cas de simulation CFD pour une configuration donnée de garde au sol."""

    case_name: str
    ride_height_mm: float
    velocity_ms: float
    density_kg_m3: float
    ref_area_m2: float
    downforce_n: float
    drag_n: float
    pitch_moment_nm: float | None = None
    solver: str = "csv"


@dataclass(frozen=True)
class AeroMetrics:
    """Grandeurs aérodynamiques adimensionnelles calculées pour un cas."""

    case_name: str
    ride_height_mm: float
    dynamic_pressure_pa: float
    downforce_n: float
    drag_n: float
    cz: float
    cx: float
    efficiency: float


@dataclass(frozen=True)
class RideHeightPoint:
    """Point d'un balayage en garde au sol enrichi du gradient local de déportance."""

    metrics: AeroMetrics
    dcz_dh_per_mm: float | None
    stall_suspected: bool


@dataclass(frozen=True)
class SweepAnalysis:
    """Synthèse complète d'une campagne paramétrique en hauteur de caisse."""

    points: tuple[RideHeightPoint, ...]
    peak_downforce_height_mm: float
    peak_cz: float
    best_efficiency_height_mm: float
    best_efficiency: float
    stall_heights_mm: tuple[float, ...]
