#!/usr/bin/env python3
"""
build_seed_json.py — Generate runtime seed files from canonical episode data.

Reads 8 episode files from data/processed/episodes/ and writes 7 seed files
to data/processed/. Also removes obsolete seed files.

Usage:
    python scripts/build_seed_json.py
"""

import json
import math
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EPISODES_DIR = PROJECT_ROOT / "data" / "processed" / "episodes"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

EPISODE_FILES = {
    "arrondissements": "arrondissements_seed_done.json",
    "restaurants": "restaurants_by_arrondissement_done.json",
    "complaints": "complaints_by_arrondissement_done.json",
    "greenspace": "greenspace_by_arrondissement_done.json",
    "sewers": "sewers_proxy_by_arrondissement_done.json",
    "metro": "metro_by_arrondissement_done.json",
    "construction": "construction_sites_by_arrondissement_done.json",
    "candidates": "candidate_policy_measures_done.json",
}

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

FACTOR_CONFIG = {
    "food_density": {
        "episode_key": "restaurants",
        "raw_field": "food_places_per_km2",
        "raw_unit": "food_places/km²",
        "label_fr": "Densité alimentaire",
        "source_field": "source_dataset_name",
        "tiers": 4,
        "multipliers": [0.85, 1.00, 1.15, 1.30],
    },
    "observed_pressure": {
        "episode_key": "complaints",
        "raw_field": "complaints_per_km2",
        "raw_unit": "complaints/km²",
        "label_fr": "Pression observée",
        "source_field": "source_dataset_name",
        "tiers": 5,
        "multipliers": [0.85, 0.95, 1.05, 1.20, 1.40],
    },
    "shelter_habitat": {
        "episode_key": "greenspace",
        "raw_field": "green_space_pct",
        "raw_unit": "%",
        "label_fr": "Habitat-abri",
        "source_field": "source_dataset_name",
        "tiers": 4,
        "multipliers": [0.95, 1.00, 1.10, 1.20],
    },
    "sewer_connectivity": {
        "episode_key": "sewers",
        "raw_field": "derived.sewer_proxy_index",
        "raw_unit": "index (0-1)",
        "label_fr": "Connectivité des égouts",
        "source_field": "source_dataset_name",
        "tiers": 3,
        "multipliers": [0.98, 1.04, 1.10],
    },
    "metro_connectivity": {
        "episode_key": "metro",
        "raw_field": "stations_per_km2",
        "raw_unit": "stations/km²",
        "label_fr": "Connectivité du métro",
        "source_field": "source_dataset_name",
        "tiers": 4,
        "multipliers": [0.95, 1.00, 1.10, 1.20],
    },
    "construction_disruption": {
        "episode_key": "construction",
        "raw_field": "construction_sites_per_km2",
        "raw_unit": "sites/km²",
        "label_fr": "Perturbation des chantiers",
        "source_field": "source_dataset_name",
        "tiers": 4,
        "multipliers": [0.95, 1.00, 1.12, 1.25],
    },
}

TOPIC_RUBRIC = [
    # (min_score, max_score, label, multiplier)
    (0.75, 1.01, "strong_helpful", 0.92),
    (0.50, 0.75, "moderate_helpful", 0.97),
    (0.25, 0.50, "neutral_or_unclear", 1.00),
    (0.01, 0.25, "weak_or_delayed", 1.03),
    (0.00, 0.01, "counterproductive_or_absent", 1.06),
]

CANDIDATE_COLORS = {
    "PS": "#FF6B6B",
    "LR": "#4A90D9",
    "Horizons": "#FF9F1C",
    "LFI": "#D62828",
    "RN": "#1B2A4A",
    "REC": "#6A0DAD",
}

CANDIDATE_URLS = {
    "emmanuel_gregoire": "https://emmanuel-gregoire-2026.fr/programme/",
    "rachida_dati": "https://rachidadati2026.com/",
    "pierre_yves_bournazel": "https://bournazel.paris/",
    "sophia_chikirou": "https://sophiapourparis.fr/le-programme/",
    "thierry_mariani": "https://www.mariani-2026.fr/Le-programme",
    "sarah_knafo": "https://sarahpourparis.fr/unevilleheureuse",
}

TOPICS_META = [
    {
        "topic_id": "densite_alimentaire",
        "label_en": "Food Density",
        "label_fr": "Densité alimentaire",
        "graph_label_fr": "densité alimentaire",
        "affects_dimension": "food_density",
        "why_it_matters": "Les politiques de régulation des commerces alimentaires affectent directement les ressources disponibles pour les rats.",
    },
    {
        "topic_id": "pression_observee",
        "label_en": "Observed Pressure",
        "label_fr": "Pression observée",
        "graph_label_fr": "pression observée",
        "affects_dimension": "observed_pressure",
        "why_it_matters": "Les mesures de gestion des déchets et de propreté réduisent les signalements de nuisibles.",
    },
    {
        "topic_id": "habitat_abri",
        "label_en": "Shelter Habitat",
        "label_fr": "Habitat-abri",
        "graph_label_fr": "habitat-abri",
        "affects_dimension": "shelter_habitat",
        "why_it_matters": "Les espaces verts et friches offrent des abris aux rats ; leur gestion influence la population.",
    },
    {
        "topic_id": "connectivite_egouts",
        "label_en": "Sewer Connectivity",
        "label_fr": "Connectivité des égouts",
        "graph_label_fr": "connectivité des égouts",
        "affects_dimension": "sewer_connectivity",
        "why_it_matters": "Le réseau d'égouts est le principal habitat souterrain des rats parisiens.",
    },
    {
        "topic_id": "connectivite_metro",
        "label_en": "Metro Connectivity",
        "label_fr": "Connectivité du métro",
        "graph_label_fr": "connectivité du métro",
        "affects_dimension": "metro_connectivity",
        "why_it_matters": "Les tunnels et stations de métro servent de corridors de déplacement pour les rats.",
    },
    {
        "topic_id": "perturbation_chantiers",
        "label_en": "Construction Disruption",
        "label_fr": "Perturbation des chantiers",
        "graph_label_fr": "perturbation des chantiers",
        "affects_dimension": "construction_disruption",
        "why_it_matters": "Les chantiers perturbent les terriers et déplacent les populations de rats en surface.",
    },
    {
        "topic_id": "implementation_capacity",
        "label_en": "Implementation Capacity",
        "label_fr": "Capacité de mise en œuvre",
        "graph_label_fr": "capacité de mise en œuvre",
        "affects_dimension": None,
        "why_it_matters": "La capacité d'un candidat à exécuter ses promesses détermine l'impact réel de ses politiques.",
    },
]

ALL_TOPIC_IDS = [t["topic_id"] for t in TOPICS_META]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def load_episode(key: str) -> list | dict:
    """Load an episode file, returning the data array or full object."""
    path = EPISODES_DIR / EPISODE_FILES[key]
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    # Most files have {metadata, data} structure; sewers is a plain list
    if isinstance(raw, list):
        return raw
    return raw.get("data", raw)


def get_nested(obj: dict, dotted_key: str):
    """Retrieve a value using a dot-separated key path."""
    parts = dotted_key.split(".")
    for p in parts:
        obj = obj[p]
    return obj


def quantile_rank_assign(values_by_id: dict, n_tiers: int, multipliers: list) -> dict:
    """
    Rank-based quantile assignment.
    Returns {id: (normalized_value, multiplier, tier_index)}.
    """
    sorted_items = sorted(values_by_id.items(), key=lambda x: x[1])
    n = len(sorted_items)
    result = {}
    for rank_0, (item_id, raw_val) in enumerate(sorted_items):
        rank_1 = rank_0 + 1  # 1-based rank
        normalized = rank_1 / n  # quantile position 0..1
        # Determine tier: equal-size bins
        tier_size = n / n_tiers
        tier_idx = min(int(rank_0 / tier_size), n_tiers - 1)
        result[item_id] = (round(normalized, 4), multipliers[tier_idx], tier_idx)
    return result


def score_to_rubric(score: float) -> tuple:
    """Map evidence density score to (label, multiplier)."""
    for min_s, max_s, label, mult in TOPIC_RUBRIC:
        if min_s <= score < max_s:
            return label, mult
    # Fallback: score >= 1.0
    return "strong_helpful", 0.92


def has_credible_evidence(topic_data: dict) -> bool:
    """Project rule: missing credible evidence must not change the multiplier."""
    if topic_data.get("coverage_status") == "high_confidence_evidence_found":
        return True
    return bool(topic_data.get("measures"))


def topic_to_rubric(topic_data: dict) -> tuple[str, float]:
    """Apply the score rubric, with the no-evidence override from Project.md §4.5."""
    if not has_credible_evidence(topic_data):
        return "neutral_or_unclear", 1.00
    return score_to_rubric(topic_data.get("score", 0.0))


def normalize_source_type(source_type: str) -> str:
    """Map source types from the research dataset to the seed contract."""
    if source_type in {"official", "interview", "debate"}:
        return source_type
    return "press"


def label_short(num: int) -> str:
    """Generate French short label: 1er, 2e, ..., 20e."""
    if num == 1:
        return "1er"
    return f"{num}e"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Seed builders
# ---------------------------------------------------------------------------


def build_arrondissements_seed(episodes: dict) -> list:
    """Output 1: arrondissements_seed.json"""
    arr_data = episodes["arrondissements"]
    result = []
    for rec in arr_data:
        result.append({
            "arrondissement_id": rec["arrondissement_id"],
            "number": rec["arrondissement_number"],
            "name_fr": rec["arrondissement_name_fr"],
            "area_km2": rec["area_km2"],
            "label_short": label_short(rec["arrondissement_number"]),
        })
    return sorted(result, key=lambda x: x["number"])


def build_district_factors_seed(episodes: dict) -> list:
    """Output 2: district_factors_seed.json — 120 rows (20 arr × 6 factors)."""
    result = []
    factor_counter = 0

    for factor_type, cfg in FACTOR_CONFIG.items():
        episode_data = episodes[cfg["episode_key"]]

        # Build {arr_id: raw_value} map
        values_by_id = {}
        source_by_id = {}
        for rec in episode_data:
            arr_id = rec["arrondissement_id"]
            raw_val = get_nested(rec, cfg["raw_field"])
            values_by_id[arr_id] = raw_val
            source_by_id[arr_id] = rec.get(cfg["source_field"], "")

        # Compute quantile assignments
        assignments = quantile_rank_assign(
            values_by_id, cfg["tiers"], cfg["multipliers"]
        )

        for arr_id in sorted(values_by_id.keys()):
            factor_counter += 1
            norm_val, multiplier, _ = assignments[arr_id]
            result.append({
                "factor_id": f"factor_{factor_counter:03d}",
                "arrondissement_id": arr_id,
                "factor_type": factor_type,
                "factor_label_fr": cfg["label_fr"],
                "raw_value": round(values_by_id[arr_id], 4),
                "raw_unit": cfg["raw_unit"],
                "normalized_value": norm_val,
                "multiplier": multiplier,
                "source_dataset_name": source_by_id[arr_id],
            })

    return result


def build_candidates_seed(episodes: dict) -> list:
    """Output 3: candidates_seed.json — 6 candidates."""
    cand_raw = episodes["candidates"]
    ts = now_iso()
    result = []

    for cid, cdata in cand_raw.items():
        party_short = cdata["party_short"]

        # Compute overall policy multiplier
        topic_multipliers = []
        for topic_id in ALL_TOPIC_IDS:
            _, mult = topic_to_rubric(cdata["policies"].get(topic_id, {}))
            topic_multipliers.append(mult)

        product = 1.0
        for m in topic_multipliers:
            product *= m
        overall = max(0.80, min(1.12, round(product, 4)))

        # Get campaign URL from our canonical table, fallback to sources
        campaign_url = CANDIDATE_URLS.get(cid, "")
        if not campaign_url and cdata.get("sources"):
            campaign_url = cdata["sources"][0]

        # Primary press URL from sources_catalog
        primary_press_url = ""
        for src in cdata.get("sources_catalog", []):
            if src.get("source_type") in ("major_media",):
                primary_press_url = src.get("source_url", "")
                break

        result.append({
            "candidate_id": cid,
            "name": cdata["name"],
            "party": cdata["party"],
            "party_short": party_short,
            "campaign_url": campaign_url,
            "primary_press_url": primary_press_url,
            "color_hex": CANDIDATE_COLORS.get(party_short, "#888888"),
            "policy_multiplier_overall": overall,
            "notes": cdata.get("audit_summary", {}).get("notes", ""),
        })

    return result


def build_policy_topics_seed() -> list:
    """Output 4: policy_topics_seed.json — 7 topics."""
    return TOPICS_META


def build_candidate_policy_measures_seed(episodes: dict) -> list:
    """Output 5: candidate_policy_measures_seed.json — flattened measures."""
    cand_raw = episodes["candidates"]
    result = []
    measure_counter = 0

    for cid, cdata in cand_raw.items():
        for topic_id, tdata in cdata["policies"].items():
            # Get the topic multiplier for this candidate-topic
            _, topic_mult = topic_to_rubric(tdata)

            for m in tdata.get("measures", []):
                measure_counter += 1
                result.append({
                    "measure_id": f"measure_{measure_counter:03d}",
                    "candidate_id": cid,
                    "topic_id": topic_id,
                    "description_fr": m.get("measure", m.get("description", "")),
                    "source_type": normalize_source_type(m.get("source_type", "official")),
                    "source_url": m.get("source_url", ""),
                    "publish_date": m.get("publish_date"),
                    "evidence_status": m.get("evidence_status", "not_found"),
                    "confidence": m.get("confidence", "low"),
                    "evidence_quote": m.get("description", ""),
                    "score_delta": m.get("evidence_count", 0) * 0.25,
                    "topic_multiplier": topic_mult,
                })

    return result


def build_candidate_topic_scores_seed(episodes: dict) -> list:
    """Output 6: candidate_topic_scores_seed.json — 42 rows (6 × 7)."""
    cand_raw = episodes["candidates"]
    ts = now_iso()
    result = []
    score_counter = 0

    for cid, cdata in cand_raw.items():
        for topic_id in ALL_TOPIC_IDS:
            score_counter += 1
            tdata = cdata["policies"].get(topic_id, {})
            score = tdata.get("score", 0.0)
            label, mult = topic_to_rubric(tdata)
            measures = tdata.get("measures", [])

            # Build rationale
            if measures:
                measure_summaries = "; ".join(
                    m.get("measure", "")[:80] for m in measures[:3]
                )
                rationale = f"Score {score} basé sur {len(measures)} mesure(s): {measure_summaries}"
            else:
                status = tdata.get("coverage_status", "no_evidence")
                rationale = f"Score {score} — {status}"

            result.append({
                "score_id": f"score_{score_counter:03d}",
                "candidate_id": cid,
                "topic_id": topic_id,
                "score_label": label,
                "topic_multiplier": mult,
                "scoring_rationale": rationale,
                "evidence_count": len(measures),
                "collected_at": ts,
            })

    return result


def build_evidence_index(episodes: dict) -> dict:
    """Output 7: evidence_index.json — local fallback for explanation."""
    cand_raw = episodes["candidates"]

    # Candidate summaries
    candidate_summaries = {}
    for cid, cdata in cand_raw.items():
        topic_scores = {}
        for topic_id in ALL_TOPIC_IDS:
            tdata = cdata["policies"].get(topic_id, {})
            score = tdata.get("score", 0.0)
            label, mult = topic_to_rubric(tdata)
            topic_scores[topic_id] = {
                "score": score,
                "score_label": label,
                "multiplier": mult,
            }

        # Overall multiplier
        product = 1.0
        for ts_data in topic_scores.values():
            product *= ts_data["multiplier"]
        overall = max(0.80, min(1.12, round(product, 4)))

        # Collect all source URLs
        source_urls = list(set(
            m.get("source_url", "")
            for tdata in cdata["policies"].values()
            for m in tdata.get("measures", [])
            if m.get("source_url")
        ))

        # Top explanation bullets
        bullets = []
        for topic_id in ALL_TOPIC_IDS:
            tdata = cdata["policies"].get(topic_id, {})
            measures = tdata.get("measures", [])
            if measures:
                bullets.append(
                    f"{topic_id}: {len(measures)} mesure(s), score={tdata.get('score', 0)}"
                )
            else:
                bullets.append(f"{topic_id}: aucune mesure trouvée")

        candidate_summaries[cid] = {
            "name": cdata["name"],
            "party": cdata["party"],
            "party_short": cdata["party_short"],
            "campaign_url": CANDIDATE_URLS.get(cid, ""),
            "primary_press_url": next(
                (
                    src.get("source_url", "")
                    for src in cdata.get("sources_catalog", [])
                    if src.get("source_type") == "major_media"
                ),
                "",
            ),
            "topic_scores": topic_scores,
            "policy_multiplier_overall": overall,
            "source_urls": source_urls,
            "explanation_bullets": bullets,
            "measures_by_topic": {
                topic_id: [
                    {
                        "description_fr": m.get("measure", ""),
                        "source_type": normalize_source_type(m.get("source_type", "official")),
                        "source_url": m.get("source_url", ""),
                        "publish_date": m.get("publish_date"),
                        "evidence_status": m.get("evidence_status", "not_found"),
                        "confidence": m.get("confidence", "low"),
                        "evidence_quote": m.get("description", ""),
                    }
                    for m in cdata["policies"].get(topic_id, {}).get("measures", [])
                ]
                for topic_id in ALL_TOPIC_IDS
            },
        }

    # Arrondissement summaries
    episodes_by_arrondissement = {
        "restaurants": {
            rec["arrondissement_id"]: rec for rec in episodes["restaurants"]
        },
        "complaints": {
            rec["arrondissement_id"]: rec for rec in episodes["complaints"]
        },
        "greenspace": {
            rec["arrondissement_id"]: rec for rec in episodes["greenspace"]
        },
        "sewers": {
            rec["arrondissement_id"]: rec for rec in episodes["sewers"]
        },
        "metro": {
            rec["arrondissement_id"]: rec for rec in episodes["metro"]
        },
        "construction": {
            rec["arrondissement_id"]: rec for rec in episodes["construction"]
        },
    }

    arrondissement_summaries = {}
    for factor_type, cfg in FACTOR_CONFIG.items():
        episode_data = episodes[cfg["episode_key"]]
        for rec in episode_data:
            arr_id = rec["arrondissement_id"]
            if arr_id not in arrondissement_summaries:
                arrondissement_summaries[arr_id] = {
                    "arrondissement_number": rec.get("arrondissement_number"),
                    "arrondissement_name_fr": rec.get("arrondissement_name_fr"),
                    "factors": {},
                    "evidence_nodes": {},
                }
            raw_val = get_nested(rec, cfg["raw_field"])
            arrondissement_summaries[arr_id]["factors"][factor_type] = {
                "factor_label_fr": cfg["label_fr"],
                "raw_value": round(raw_val, 4),
                "raw_unit": cfg["raw_unit"],
                "source": rec.get(cfg["source_field"], ""),
            }

    for arr_id, summary in arrondissement_summaries.items():
        restaurant = episodes_by_arrondissement["restaurants"].get(arr_id)
        complaints = episodes_by_arrondissement["complaints"].get(arr_id)
        greenspace = episodes_by_arrondissement["greenspace"].get(arr_id)
        sewer = episodes_by_arrondissement["sewers"].get(arr_id)
        metro = episodes_by_arrondissement["metro"].get(arr_id)
        construction = episodes_by_arrondissement["construction"].get(arr_id)

        if restaurant:
            summary["evidence_nodes"]["Restaurants"] = {
                "record_id": restaurant.get("record_id"),
                "num_restaurants": restaurant.get("num_restaurants"),
                "num_cafes": restaurant.get("num_cafes"),
                "num_bakeries": restaurant.get("num_bakeries"),
                "num_food_places_total": restaurant.get("num_food_places_total"),
                "food_places_per_km2": restaurant.get("food_places_per_km2"),
                "year_reference": restaurant.get("year_reference"),
                "source_dataset_name": restaurant.get("source_dataset_name"),
                "source_url": restaurant.get("source_url"),
            }

        if complaints:
            summary["evidence_nodes"]["Plaintes"] = {
                "arrondissement_id": complaints.get("arrondissement_id"),
                "total_complaints": complaints.get("total_complaints"),
                "rat_complaints_count": complaints.get("rat_complaints"),
                "waste_complaints_count": complaints.get("waste_complaints", {}).get("count"),
                "sanitation_complaints_count": complaints.get("sanitation_complaints", {}).get("count"),
                "waste_complaints": complaints.get("waste_complaints"),
                "sanitation_complaints": complaints.get("sanitation_complaints"),
                "complaints_per_km2": complaints.get("complaints_per_km2"),
                "year_reference": complaints.get("year_reference"),
                "source_dataset_name": complaints.get("source_dataset_name"),
                "source_url": complaints.get("source_url"),
            }

        if greenspace:
            summary["evidence_nodes"]["Espaces verts"] = {
                "record_id": greenspace.get("record_id"),
                "area_greenspace_km2": greenspace.get("area_greenspace_km2"),
                "area_park_km2": greenspace.get("area_park_km2"),
                "green_space_pct": greenspace.get("green_space_pct"),
                "year_reference": greenspace.get("year_reference"),
                "source_dataset_name": greenspace.get("source_dataset_name"),
                "source_url": greenspace.get("source_url"),
            }

        if sewer:
            summary["evidence_nodes"]["Égouts"] = {
                "arrondissement_id": sewer.get("arrondissement_id"),
                "sewer_proxy_index": sewer.get("derived", {}).get("sewer_proxy_index"),
                "sewer_connectivity_multiplier": sewer.get("derived", {}).get("sewer_connectivity_multiplier"),
                "main_sewer_map_score": sewer.get("apur_map", {}).get("main_sewer_map_score"),
                "street_density_score": sewer.get("osm", {}).get("street_density_score"),
                "confidence": sewer.get("confidence"),
                "source_dataset_name": sewer.get("source_dataset_name"),
            }

        if metro:
            summary["evidence_nodes"]["Stations"] = {
                "record_id": metro.get("record_id"),
                "num_metro_stations": metro.get("num_metro_stations"),
                "num_rer_stations": metro.get("num_rer_stations"),
                "num_train_stations": metro.get("num_train_stations"),
                "num_total_stations": metro.get("num_total_stations"),
                "stations_per_km2": metro.get("stations_per_km2"),
                "year_reference": metro.get("year_reference"),
                "source_dataset_name": metro.get("source_dataset_name"),
                "source_url": metro.get("source_url"),
            }

        if construction:
            summary["evidence_nodes"]["Chantiers"] = {
                "record_id": construction.get("record_id"),
                "num_active_construction_sites": construction.get("num_active_construction_sites"),
                "breakdown": construction.get("breakdown"),
                "construction_sites_per_km2": construction.get("construction_sites_per_km2"),
                "year_reference": construction.get("year_reference"),
                "source_dataset_name": construction.get("source_dataset_name"),
                "source_url": construction.get("source_url"),
            }

    return {
        "generated_at": now_iso(),
        "candidate_summaries": candidate_summaries,
        "arrondissement_summaries": arrondissement_summaries,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def write_json(data, filename: str):
    path = OUTPUT_DIR / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    count = len(data) if isinstance(data, list) else "object"
    print(f"  ✓ {filename} ({count} records)")


def remove_obsolete(filename: str):
    path = OUTPUT_DIR / filename
    if path.exists():
        path.unlink()
        print(f"  ✗ Removed obsolete {filename}")


def main():
    print("Loading episode files...")
    episodes = {}
    for key, filename in EPISODE_FILES.items():
        path = EPISODES_DIR / filename
        if not path.exists():
            print(f"  ERROR: missing {path}")
            sys.exit(1)
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        if isinstance(raw, list):
            episodes[key] = raw
        elif "data" in raw:
            episodes[key] = raw["data"]
        elif "candidates" in raw:
            episodes[key] = raw["candidates"]
        else:
            episodes[key] = raw
    print(f"  Loaded {len(episodes)} episode files.\n")

    print("Building seed files...")

    # 1. Arrondissements
    arr_seed = build_arrondissements_seed(episodes)
    write_json(arr_seed, "arrondissements_seed.json")

    # 2. District factors
    df_seed = build_district_factors_seed(episodes)
    write_json(df_seed, "district_factors_seed.json")

    # 3. Candidates
    cand_seed = build_candidates_seed(episodes)
    write_json(cand_seed, "candidates_seed.json")

    # 4. Policy topics
    topics_seed = build_policy_topics_seed()
    write_json(topics_seed, "policy_topics_seed.json")

    # 5. Candidate policy measures
    measures_seed = build_candidate_policy_measures_seed(episodes)
    write_json(measures_seed, "candidate_policy_measures_seed.json")

    # 6. Candidate topic scores
    scores_seed = build_candidate_topic_scores_seed(episodes)
    write_json(scores_seed, "candidate_topic_scores_seed.json")

    # 7. Evidence index
    evidence = build_evidence_index(episodes)
    write_json(evidence, "evidence_index.json")

    # Cleanup obsolete files
    print("\nCleaning up obsolete files...")
    remove_obsolete("candidate_multiplier_seed.json")
    remove_obsolete("arrondissement_factors_seed.json")

    # Verification
    print("\n--- Verification ---")
    print(f"  arrondissements_seed.json: {len(arr_seed)} records (expect 20)")
    print(f"  district_factors_seed.json: {len(df_seed)} records (expect 120)")
    print(f"  candidates_seed.json: {len(cand_seed)} records (expect 6)")
    print(f"  policy_topics_seed.json: {len(topics_seed)} records (expect 7)")
    print(f"  candidate_policy_measures_seed.json: {len(measures_seed)} records")
    print(f"  candidate_topic_scores_seed.json: {len(scores_seed)} records (expect 42)")

    # Spot-check: arr:11 food_density
    arr11_food = [r for r in df_seed if r["arrondissement_id"] == "arr:11" and r["factor_type"] == "food_density"]
    if arr11_food:
        print(f"\n  Spot-check arr:11 food_density:")
        print(f"    raw_value = {arr11_food[0]['raw_value']}")
        print(f"    multiplier = {arr11_food[0]['multiplier']}")

    # Check thierry_mariani present
    mariani = [c for c in cand_seed if c["candidate_id"] == "thierry_mariani"]
    print(f"  Thierry Mariani present: {bool(mariani)}")

    # Check all IDs use arr:NN format
    bad_ids = [r["arrondissement_id"] for r in arr_seed if not r["arrondissement_id"].startswith("arr:")]
    print(f"  All IDs use arr:NN format: {len(bad_ids) == 0}")

    # Check multiplier ranges
    mults = [r["multiplier"] for r in df_seed]
    print(f"  Multiplier range: {min(mults)} – {max(mults)}")

    print("\nDone.")


if __name__ == "__main__":
    main()
