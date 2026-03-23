from fastapi import APIRouter, Query
from app.models.api_models import SubgraphResponse, GraphNode, GraphEdge
from app.services.fallback_service import fallback_service
from app.services.neo4j_service import get_neo4j_service
from app.services.seed_loader import seed_loader

router = APIRouter()

EVIDENCE_NODE_TYPES = {
    "food_density": "Restaurants",
    "observed_pressure": "Plaintes",
    "shelter_habitat": "Espaces verts",
    "sewer_connectivity": "Égouts",
    "metro_connectivity": "Stations",
    "construction_disruption": "Chantiers",
}


@router.get("/graph/subgraph", response_model=SubgraphResponse)
async def get_subgraph(
    entity_ids: list[str] = Query(default=[]),
    depth: int = Query(default=1, ge=1, le=3),
):
    neo4j = get_neo4j_service()
    if neo4j and neo4j.available:
        try:
            neo4j_data = await neo4j.get_subgraph(entity_ids, depth)
            if neo4j_data:
                nodes = [
                    GraphNode(
                        id=n.get("id", ""),
                        label=n.get("label", ""),
                        node_type=n.get("node_type", "unknown"),
                        properties=n.get("properties", {}),
                    )
                    for n in neo4j_data.get("nodes", [])
                ]
                edges = [
                    GraphEdge(
                        source=e.get("source", ""),
                        target=e.get("target", ""),
                        relation=e.get("relation", ""),
                    )
                    for e in neo4j_data.get("edges", [])
                ]
                return SubgraphResponse(nodes=nodes, edges=edges, source="neo4j")
        except Exception:
            pass

    # Local fallback: build a mini graph from seed data
    nodes_by_id: dict[str, GraphNode] = {}
    edges: list[GraphEdge] = []

    for c in seed_loader.get_all_candidates():
        nodes_by_id[c.candidate_id] = GraphNode(
            id=c.candidate_id,
            label=c.name,
            node_type="Candidat",
            properties={
                "party": c.party,
                "party_short": c.party_short,
                "campaign_url": c.campaign_url,
                "primary_press_url": c.primary_press_url,
                "color_hex": c.color_hex,
                "policy_multiplier_overall": c.policy_multiplier_overall,
                "notes": c.notes,
            },
        )

    for t in seed_loader.get_all_topics():
        nodes_by_id[t.topic_id] = GraphNode(
            id=t.topic_id,
            label=t.graph_label_fr,
            node_type="SujetPolitique",
            properties={
                "label_en": t.label_en,
                "label_fr": t.label_fr,
                "affects_dimension": t.affects_dimension,
                "why_it_matters": t.why_it_matters,
            },
        )

    for c in seed_loader.get_all_candidates():
        for score in seed_loader.get_all_topic_scores_for_candidate(c.candidate_id):
            edges.append(
                GraphEdge(
                    source=c.candidate_id,
                    target=score.topic_id,
                    relation="évalue le sujet",
                )
            )

        for measure in seed_loader.get_measures_for_candidate(c.candidate_id):
            nodes_by_id[measure.measure_id] = GraphNode(
                id=measure.measure_id,
                label=measure.description_fr,
                node_type="MesurePolitique",
                properties={
                    "candidate_id": measure.candidate_id,
                    "topic_id": measure.topic_id,
                    "source_type": measure.source_type,
                    "source_url": measure.source_url,
                    "publish_date": measure.publish_date,
                    "evidence_status": measure.evidence_status,
                    "confidence": measure.confidence,
                    "evidence_quote": measure.evidence_quote,
                    "score_delta": measure.score_delta,
                    "topic_multiplier": measure.topic_multiplier,
                },
            )
            edges.append(
                GraphEdge(
                    source=c.candidate_id,
                    target=measure.measure_id,
                    relation="propose",
                )
            )
            edges.append(
                GraphEdge(
                    source=measure.measure_id,
                    target=measure.topic_id,
                    relation="relève du sujet",
                )
            )

    factor_nodes: dict[str, GraphNode] = {}
    arrondissement_evidence = fallback_service.get_all_arrondissement_summaries_local()
    for arrondissement in seed_loader.get_all_arrondissements():
        nodes_by_id[arrondissement.arrondissement_id] = GraphNode(
            id=arrondissement.arrondissement_id,
            label=arrondissement.name_fr,
            node_type="Arrondissement",
            properties={
                "number": arrondissement.number,
                "area_km2": arrondissement.area_km2,
                "label_short": arrondissement.label_short,
            },
        )

        for factor in seed_loader.get_factors(arrondissement.arrondissement_id):
            factor_node_id = f"factor:{factor.factor_type}"
            if factor_node_id not in factor_nodes:
                factor_nodes[factor_node_id] = GraphNode(
                    id=factor_node_id,
                    label=factor.factor_label_fr,
                    node_type="FacteurSimulation",
                    properties={"factor_type": factor.factor_type},
                )

            evidence_node_id = f"evidence:{arrondissement.arrondissement_id}:{factor.factor_type}"
            extra_evidence = arrondissement_evidence.get(arrondissement.arrondissement_id, {}).get(
                "evidence_nodes",
                {},
            ).get(EVIDENCE_NODE_TYPES.get(factor.factor_type, "Preuve"), {})
            nodes_by_id[evidence_node_id] = GraphNode(
                id=evidence_node_id,
                label=EVIDENCE_NODE_TYPES.get(factor.factor_type, "Preuve"),
                node_type=EVIDENCE_NODE_TYPES.get(factor.factor_type, "Preuve"),
                properties={
                    "arrondissement_id": factor.arrondissement_id,
                    "factor_type": factor.factor_type,
                    "factor_label_fr": factor.factor_label_fr,
                    "raw_value": factor.raw_value,
                    "raw_unit": factor.raw_unit,
                    "normalized_value": factor.normalized_value,
                    "multiplier": factor.multiplier,
                    "source_dataset_name": factor.source_dataset_name,
                    **extra_evidence,
                },
            )
            edges.append(
                GraphEdge(
                    source=evidence_node_id,
                    target=arrondissement.arrondissement_id,
                    relation="se situe dans",
                )
            )
            edges.append(
                GraphEdge(
                    source=evidence_node_id,
                    target=factor_node_id,
                    relation="relève du facteur",
                )
            )

    # Add IMPACT_SUR edges (SujetPolitique → evidence nodes)
    for t in seed_loader.get_all_topics():
        factor_type = t.affects_dimension
        if not factor_type:
            continue
        for arrondissement in seed_loader.get_all_arrondissements():
            evidence_node_id = f"evidence:{arrondissement.arrondissement_id}:{factor_type}"
            if evidence_node_id in nodes_by_id:
                edges.append(
                    GraphEdge(
                        source=t.topic_id,
                        target=evidence_node_id,
                        relation="impact sur",
                    )
                )

    nodes = list(nodes_by_id.values()) + list(factor_nodes.values())

    # Filter by entity_ids if provided
    if entity_ids:
        visible_ids = set(entity_ids) & {n.id for n in nodes}
        for _ in range(depth):
            expanded_ids = set(visible_ids)
            for e in edges:
                if e.source in visible_ids or e.target in visible_ids:
                    expanded_ids.add(e.source)
                    expanded_ids.add(e.target)
            visible_ids = expanded_ids
        nodes = [n for n in nodes if n.id in visible_ids]
        edges = [e for e in edges if e.source in visible_ids and e.target in visible_ids]

    return SubgraphResponse(nodes=nodes, edges=edges, source="local")
