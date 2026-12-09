"""Parseurs de fichiers de résultats CFD (CSV génériques et OpenFOAM forceCoeffs)."""

from __future__ import annotations

import csv
from pathlib import Path
from statistics import fmean

from .models import SimulationCase

_COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "case_name": ("case_name", "case", "nom", "cas"),
    "ride_height_mm": ("ride_height_mm", "h_mm", "garde_au_sol_mm", "height_mm"),
    "velocity_ms": ("velocity_ms", "v_ms", "vitesse_ms"),
    "density_kg_m3": ("density_kg_m3", "rho_kg_m3", "rho"),
    "ref_area_m2": ("ref_area_m2", "s_m2", "area_m2", "surface_m2"),
    "downforce_n": ("downforce_n", "fz_n", "deportance_n"),
    "drag_n": ("drag_n", "fx_n", "trainee_n"),
    "pitch_moment_nm": ("pitch_moment_nm", "my_nm"),
}


def _resolve_columns(fieldnames: list[str]) -> dict[str, str]:
    normalized = {name.strip().lower(): name for name in fieldnames}
    resolved: dict[str, str] = {}
    for canonical, aliases in _COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in normalized:
                resolved[canonical] = normalized[alias]
                break

    required = {
        "ride_height_mm",
        "velocity_ms",
        "density_kg_m3",
        "ref_area_m2",
        "downforce_n",
        "drag_n",
    }
    missing = sorted(required - resolved.keys())
    if missing:
        raise ValueError(f"Colonnes obligatoires manquantes dans le CSV : {', '.join(missing)}")
    return resolved


def _parse_float(raw: str | None, field: str, line_num: int) -> float:
    if raw is None or not raw.strip():
        raise ValueError(f"Valeur manquante pour '{field}' à la ligne {line_num}.")
    try:
        return float(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Nombre invalide '{raw}' pour '{field}' à la ligne {line_num}.") from exc


def load_csv_cases(path: Path) -> list[SimulationCase]:
    """Charge une campagne de cas CFD depuis un fichier CSV."""
    if not path.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {path}")

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"En-tête CSV manquant dans {path}.")
        cols = _resolve_columns(list(reader.fieldnames))

        cases: list[SimulationCase] = []
        for idx, row in enumerate(reader, start=2):
            case_name = (
                row[cols["case_name"]].strip()
                if "case_name" in cols and row.get(cols["case_name"])
                else f"cas_{idx - 1}"
            )
            pitch = None
            if "pitch_moment_nm" in cols and row.get(cols["pitch_moment_nm"], "").strip():
                pitch = _parse_float(row[cols["pitch_moment_nm"]], "pitch_moment_nm", idx)

            cases.append(
                SimulationCase(
                    case_name=case_name,
                    ride_height_mm=_parse_float(row[cols["ride_height_mm"]], "ride_height_mm", idx),
                    velocity_ms=_parse_float(row[cols["velocity_ms"]], "velocity_ms", idx),
                    density_kg_m3=_parse_float(row[cols["density_kg_m3"]], "density_kg_m3", idx),
                    ref_area_m2=_parse_float(row[cols["ref_area_m2"]], "ref_area_m2", idx),
                    downforce_n=_parse_float(row[cols["downforce_n"]], "downforce_n", idx),
                    drag_n=_parse_float(row[cols["drag_n"]], "drag_n", idx),
                    pitch_moment_nm=pitch,
                    solver="csv",
                )
            )
    if not cases:
        raise ValueError(f"Aucune ligne de données dans {path}.")
    return cases


def load_openfoam_force_coeffs(
    path: Path,
    *,
    case_name: str,
    ride_height_mm: float,
    velocity_ms: float,
    density_kg_m3: float = 1.225,
    ref_area_m2: float = 1.5,
    tail_fraction: float = 0.2,
    lift_sign_downforce: float = -1.0,
) -> SimulationCase:
    """Lit un fichier OpenFOAM forceCoeffs.dat et moyenne les derniers pas de temps.

    Convention par défaut : dans OpenFOAM avec Z vers le haut, un appui (downforce)
    correspond à Cl < 0 ; `lift_sign_downforce=-1.0` convertit Cl en déportance positive.
    """
    if not path.is_file():
        raise FileNotFoundError(f"Fichier OpenFOAM introuvable : {path}")
    if not 0 < tail_fraction <= 1.0:
        raise ValueError("tail_fraction doit être dans ]0, 1].")

    cd_samples: list[float] = []
    cl_samples: list[float] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            parts = stripped.split()
            if len(parts) < 4:
                continue
            # Format standard OpenFOAM forceCoeffs : Time Cm Cd Cl ...
            cd_samples.append(float(parts[2]))
            cl_samples.append(float(parts[3]))

    if not cd_samples:
        raise ValueError(f"Aucun échantillon numérique trouvé dans {path}.")

    n_tail = max(1, int(len(cd_samples) * tail_fraction))
    mean_cd = fmean(cd_samples[-n_tail:])
    mean_cl = fmean(cl_samples[-n_tail:]) * lift_sign_downforce
    q_ref = 0.5 * density_kg_m3 * (velocity_ms ** 2) * ref_area_m2

    return SimulationCase(
        case_name=case_name,
        ride_height_mm=ride_height_mm,
        velocity_ms=velocity_ms,
        density_kg_m3=density_kg_m3,
        ref_area_m2=ref_area_m2,
        downforce_n=mean_cl * q_ref,
        drag_n=mean_cd * q_ref,
        solver="openfoam",
    )
