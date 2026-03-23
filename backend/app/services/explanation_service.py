from app.models.api_models import (
    CandidateExplanationResponse,
    ArrondissementExplanationResponse,
    TopicScoreDetail,
    PolicyMeasureDetail,
    FactorDetail,
)
from app.services.seed_loader import seed_loader
from app.services.fallback_service import fallback_service
from app.services.neo4j_service import get_neo4j_service


async def explain_candidate(candidate_id: str) -> CandidateExplanationResponse:
    candidate = seed_loader.get_candidate(candidate_id)
    if not candidate:
        raise ValueError(f"Unknown candidate_id: {candidate_id!r}")

    source = "local"

    # Try Neo4j first
    neo4j = get_neo4j_service()
    if neo4j and neo4j.available:
        try:
            neo4j_data = await neo4j.get_candidate_explanation(candidate_id)
            if neo4j_data:
                source = "neo4j"
        except Exception:
            pass

    # Build response from seed data regardless (Neo4j enriches but we always have local)
    topic_scores = seed_loader.get_all_topic_scores_for_candidate(candidate_id)
    measures = seed_loader.get_measures_for_candidate(candidate_id)
    topics_map = {t.topic_id: t for t in seed_loader.get_all_topics()}

    topic_score_details = []
    for ts in topic_scores:
        topic = topics_map.get(ts.topic_id)
        topic_score_details.append(
            TopicScoreDetail(
                topic_id=ts.topic_id,
                topic_label_fr=topic.label_fr if topic else ts.topic_id,
                score_label=ts.score_label,
                topic_multiplier=ts.topic_multiplier,
                scoring_rationale=ts.scoring_rationale,
                evidence_count=ts.evidence_count,
            )
        )

    measure_details = [
        PolicyMeasureDetail(
            measure_id=m.measure_id,
            topic_id=m.topic_id,
            description_fr=m.description_fr,
            source_type=m.source_type,
            source_url=m.source_url,
            publish_date=m.publish_date,
            evidence_status=m.evidence_status,
            confidence=m.confidence,
            evidence_quote=m.evidence_quote,
            score_delta=m.score_delta,
            topic_multiplier=m.topic_multiplier,
        )
        for m in measures
    ]

    return CandidateExplanationResponse(
        candidate_id=candidate_id,
        name=candidate.name,
        party=candidate.party,
        party_short=candidate.party_short,
        campaign_url=candidate.campaign_url,
        primary_press_url=candidate.primary_press_url,
        color_hex=candidate.color_hex,
        policy_multiplier_overall=candidate.policy_multiplier_overall,
        notes=candidate.notes,
        topic_scores=topic_score_details,
        measures=measure_details,
        source=source,
    )


async def explain_arrondissement(arr_id: str) -> ArrondissementExplanationResponse:
    arrondissement = seed_loader.get_arrondissement(arr_id)
    if not arrondissement:
        raise ValueError(f"Unknown arrondissement_id: {arr_id!r}")

    source = "local"

    # Try Neo4j first
    neo4j = get_neo4j_service()
    if neo4j and neo4j.available:
        try:
            neo4j_data = await neo4j.get_arrondissement_explanation(arr_id)
            if neo4j_data:
                source = "neo4j"
        except Exception:
            pass

    factors = seed_loader.get_factors(arr_id)
    factor_details = [
        FactorDetail(
            factor_type=f.factor_type,
            factor_label_fr=f.factor_label_fr,
            raw_value=f.raw_value,
            raw_unit=f.raw_unit,
            normalized_value=f.normalized_value,
            multiplier=f.multiplier,
            source_dataset_name=f.source_dataset_name,
        )
        for f in factors
    ]

    composite = 1.0
    for f in factors:
        composite *= f.multiplier
    composite = round(composite, 4)

    return ArrondissementExplanationResponse(
        arrondissement_id=arr_id,
        number=arrondissement.number,
        name_fr=arrondissement.name_fr,
        area_km2=arrondissement.area_km2,
        factors=factor_details,
        composite_multiplier=composite,
        source=source,
    )
