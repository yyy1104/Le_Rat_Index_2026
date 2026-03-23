import base64
import json
from app.models.api_models import SimulateResponse, FormulaBreakdown
from app.services.seed_loader import seed_loader
from app.services.multiplier_service import compute_district_multiplier, compute_candidate_multiplier

BASE_RATE = 0.02
VIRALITY_MULTIPLIER = 5.0


def _risk_level(encounters: float) -> str:
    if encounters < 25:
        return "faible"
    elif encounters < 75:
        return "modéré"
    elif encounters < 150:
        return "élevé"
    else:
        return "très élevé"


def _make_slug(candidate_id: str, arr_id: str, lifestyle_id: str) -> str:
    raw = json.dumps({"c": candidate_id, "a": arr_id, "l": lifestyle_id}, separators=(",", ":"))
    return base64.urlsafe_b64encode(raw.encode()).decode().rstrip("=")


def simulate(candidate_id: str, arrondissement_id: str, lifestyle_id: str) -> SimulateResponse:
    candidate = seed_loader.get_candidate(candidate_id)
    arrondissement = seed_loader.get_arrondissement(arrondissement_id)
    lifestyle = seed_loader.get_lifestyle(lifestyle_id)

    if not candidate:
        raise ValueError(f"Unknown candidate_id: {candidate_id!r}")
    if not arrondissement:
        raise ValueError(f"Unknown arrondissement_id: {arrondissement_id!r}")
    if not lifestyle:
        raise ValueError(f"Unknown lifestyle_id: {lifestyle_id!r}")

    factors = compute_district_multiplier(arrondissement_id)
    F = factors["food_density"]
    R = factors["observed_pressure"]
    H = factors["shelter_habitat"]
    S = factors["sewer_connectivity"]
    M = factors["metro_connectivity"]
    X = factors["construction_disruption"]

    O = lifestyle.outings_per_year
    E = lifestyle.exposure_multiplier
    C = compute_candidate_multiplier(candidate_id)

    # Core formula: O × 0.02 × F × R × H × S × M × X × E × C × V
    annual_encounters = O * BASE_RATE * F * R * H * S * M * X * E * C * VIRALITY_MULTIPLIER
    annual_encounters = round(annual_encounters, 2)

    encounter_prob_per_outing = round(annual_encounters / O, 4) if O > 0 else 0.0

    # Base urban risk without lifestyle/candidate effects
    base_urban_risk = round(O * BASE_RATE * F * R * H * S * M * X, 2)

    breakdown = FormulaBreakdown(
        O=O,
        base_rate=BASE_RATE,
        F=F,
        R=R,
        H=H,
        S=S,
        M=M,
        X=X,
        E=E,
        C=C,
    )

    return SimulateResponse(
        annual_rat_encounters=annual_encounters,
        encounter_probability_per_outing=encounter_prob_per_outing,
        base_urban_risk=base_urban_risk,
        candidate_policy_multiplier=C,
        formula_breakdown=breakdown,
        risk_level=_risk_level(annual_encounters),
        share_slug=_make_slug(candidate_id, arrondissement_id, lifestyle_id),
    )
