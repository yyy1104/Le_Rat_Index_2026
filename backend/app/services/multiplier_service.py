from app.services.seed_loader import seed_loader

FACTOR_ORDER = [
    "food_density",
    "observed_pressure",
    "shelter_habitat",
    "sewer_connectivity",
    "metro_connectivity",
    "construction_disruption",
]

CANDIDATE_MULTIPLIER_MIN = 0.80
CANDIDATE_MULTIPLIER_MAX = 1.12


def compute_district_multiplier(arr_id: str) -> dict[str, float]:
    """Returns a dict mapping factor_type -> multiplier for the given arrondissement."""
    factors = seed_loader.get_factors(arr_id)
    result: dict[str, float] = {}
    for f in factors:
        result[f.factor_type] = f.multiplier
    # Fill missing factors with 1.0
    for ft in FACTOR_ORDER:
        result.setdefault(ft, 1.0)
    return result


def compute_candidate_multiplier(candidate_id: str) -> float:
    """Returns the precomputed product of the 7 topic multipliers clipped to [0.80, 1.12]."""
    candidate = seed_loader.get_candidate(candidate_id)
    if candidate is None:
        return 1.0
    # Use precomputed value from seed data
    return candidate.policy_multiplier_overall


def compute_candidate_multiplier_from_scores(candidate_id: str) -> float:
    """Recomputes candidate multiplier from topic scores (for verification)."""
    scores = seed_loader.get_all_topic_scores_for_candidate(candidate_id)
    if not scores:
        return 1.0
    product = 1.0
    for score in scores:
        product *= score.topic_multiplier
    return max(CANDIDATE_MULTIPLIER_MIN, min(CANDIDATE_MULTIPLIER_MAX, product))
