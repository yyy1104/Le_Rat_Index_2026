"""
Sync all seed data into a local Neo4j graph using Cypher.

Usage:
    python scripts/sync_to_neo4j.py

Reads NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD from backend/.env.
Run from the project root directory.
"""

import json
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / "backend" / ".env")

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)

from neo4j import GraphDatabase

DATA_DIR = Path(__file__).parent.parent / "data" / "processed"
NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "")

# Schema.md §4.1: topic_id → evidence node label mapping
TOPIC_TO_EVIDENCE = {
    "densite_alimentaire": "Restaurants",
    "pression_observee": "Plaintes",
    "habitat_abri": "EspacesVerts",
    "connectivite_egouts": "Egouts",
    "connectivite_metro": "Stations",
    "perturbation_chantiers": "Chantiers",
}


def load_json(filename: str) -> list | dict:
    return json.loads((DATA_DIR / filename).read_text())


def clear_graph(tx):
    tx.run("MATCH (n) DETACH DELETE n")


def create_constraints(tx):
    constraints = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (a:Arrondissement) REQUIRE a.arrondissement_id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (c:Candidat) REQUIRE c.candidate_id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (t:SujetPolitique) REQUIRE t.topic_id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (m:MesurePolitique) REQUIRE m.measure_id IS UNIQUE",
    ]
    for stmt in constraints:
        tx.run(stmt)


def sync_arrondissements(tx, arrondissements: list):
    for a in arrondissements:
        tx.run(
            """
            CREATE (a:Arrondissement {
                arrondissement_id: $arrondissement_id,
                name_fr: $name_fr,
                label_short: $label_short,
                area_km2: $area_km2,
                number: $number
            })
            """,
            arrondissement_id=a["arrondissement_id"],
            name_fr=a["name_fr"],
            label_short=a.get("label_short", ""),
            area_km2=a["area_km2"],
            number=a["number"],
        )


def sync_candidates(tx, candidates: list):
    for c in candidates:
        tx.run(
            """
            CREATE (c:Candidat {
                candidate_id: $candidate_id,
                candidate_name: $name,
                party: $party,
                party_short: $party_short,
                campaign_url: $campaign_url,
                primary_press_url: $primary_press_url,
                color_hex: $color_hex,
                policy_multiplier_overall: $policy_multiplier_overall,
                notes: $notes
            })
            """,
            candidate_id=c["candidate_id"],
            name=c["name"],
            party=c["party"],
            party_short=c["party_short"],
            campaign_url=c.get("campaign_url", ""),
            primary_press_url=c.get("primary_press_url", ""),
            color_hex=c.get("color_hex", ""),
            policy_multiplier_overall=c.get("policy_multiplier_overall", 1.0),
            notes=c.get("notes", ""),
        )


def sync_topics(tx, topics: list):
    for t in topics:
        tx.run(
            """
            CREATE (t:SujetPolitique {
                topic_id: $topic_id,
                label_en: $label_en,
                label_fr: $label_fr,
                graph_label_fr: $graph_label_fr,
                affects_dimension: $affects_dimension,
                why_it_matters: $why_it_matters
            })
            """,
            topic_id=t["topic_id"],
            label_en=t.get("label_en", ""),
            label_fr=t.get("label_fr", ""),
            graph_label_fr=t.get("graph_label_fr", ""),
            affects_dimension=t.get("affects_dimension", ""),
            why_it_matters=t.get("why_it_matters", ""),
        )


def sync_measures(tx, measures: list):
    for m in measures:
        tx.run(
            """
            CREATE (m:MesurePolitique {
                measure_id: $measure_id,
                candidate_id: $candidate_id,
                topic_id: $topic_id,
                description_fr: $description_fr,
                source_type: $source_type,
                source_url: $source_url,
                publish_date: $publish_date,
                evidence_status: $evidence_status,
                confidence: $confidence,
                evidence_quote: $evidence_quote,
                score_delta: $score_delta,
                topic_multiplier: $topic_multiplier
            })
            """,
            measure_id=m["measure_id"],
            candidate_id=m["candidate_id"],
            topic_id=m["topic_id"],
            description_fr=m.get("description_fr", ""),
            source_type=m.get("source_type", ""),
            source_url=m.get("source_url", ""),
            publish_date=m.get("publish_date"),
            evidence_status=m.get("evidence_status", ""),
            confidence=m.get("confidence", ""),
            evidence_quote=m.get("evidence_quote"),
            score_delta=m.get("score_delta"),
            topic_multiplier=m.get("topic_multiplier"),
        )


def sync_evidence_nodes(tx, evidence_index: dict):
    """Create evidence nodes from evidence_index.json arrondissement summaries."""
    summaries = evidence_index.get("arrondissement_summaries", {})
    for arr_id, summary in summaries.items():
        evidence_nodes = summary.get("evidence_nodes", {})

        if "Restaurants" in evidence_nodes:
            r = evidence_nodes["Restaurants"]
            tx.run(
                """
                CREATE (n:Restaurants {
                    record_id: $record_id,
                    arrondissement_id: $arr_id,
                    num_restaurants: $num_restaurants,
                    num_cafes: $num_cafes,
                    num_bakeries: $num_bakeries,
                    num_food_places_total: $num_food_places_total,
                    food_places_per_km2: $food_places_per_km2,
                    year_reference: $year_reference,
                    source_dataset_name: $source_dataset_name
                })
                """,
                record_id=f"restaurants:{arr_id}",
                arr_id=arr_id,
                num_restaurants=r.get("num_restaurants", 0),
                num_cafes=r.get("num_cafes", 0),
                num_bakeries=r.get("num_bakeries", 0),
                num_food_places_total=r.get("num_food_places_total", 0),
                food_places_per_km2=r.get("food_places_per_km2", 0.0),
                year_reference=r.get("year_reference", 2025),
                source_dataset_name=r.get("source_dataset_name", ""),
            )

        if "Plaintes" in evidence_nodes:
            p = evidence_nodes["Plaintes"]
            tx.run(
                """
                CREATE (n:Plaintes {
                    record_id: $record_id,
                    arrondissement_id: $arr_id,
                    rat_complaints_count: $rat_complaints_count,
                    waste_complaints_count: $waste_complaints_count,
                    sanitation_complaints_count: $sanitation_complaints_count,
                    complaints_per_km2: $complaints_per_km2,
                    year_reference: $year_reference,
                    source_dataset_name: $source_dataset_name
                })
                """,
                record_id=f"complaints:{arr_id}",
                arr_id=arr_id,
                rat_complaints_count=p.get("rat_complaints_count", 0),
                waste_complaints_count=p.get("waste_complaints_count", 0),
                sanitation_complaints_count=p.get("sanitation_complaints_count", 0),
                complaints_per_km2=p.get("complaints_per_km2", 0.0),
                year_reference=p.get("year_reference", 2025),
                source_dataset_name=p.get("source_dataset_name", ""),
            )

        if "EspacesVerts" in evidence_nodes:
            g = evidence_nodes["EspacesVerts"]
            tx.run(
                """
                CREATE (n:EspacesVerts {
                    record_id: $record_id,
                    arrondissement_id: $arr_id,
                    area_greenspace_km2: $area_greenspace_km2,
                    area_park_km2: $area_park_km2,
                    green_space_pct: $green_space_pct,
                    year_reference: $year_reference,
                    source_dataset_name: $source_dataset_name
                })
                """,
                record_id=f"greenspace:{arr_id}",
                arr_id=arr_id,
                area_greenspace_km2=g.get("area_greenspace_km2", 0.0),
                area_park_km2=g.get("area_park_km2", 0.0),
                green_space_pct=g.get("green_space_pct", 0.0),
                year_reference=g.get("year_reference", 2025),
                source_dataset_name=g.get("source_dataset_name", ""),
            )

        if "Egouts" in evidence_nodes:
            s = evidence_nodes["Egouts"]
            tx.run(
                """
                CREATE (n:Egouts {
                    record_id: $record_id,
                    arrondissement_id: $arr_id,
                    sewer_proxy_index: $sewer_proxy_index,
                    sewer_connectivity_multiplier: $sewer_connectivity_multiplier,
                    confidence: $confidence,
                    year_reference: $year_reference,
                    source_dataset_name: $source_dataset_name
                })
                """,
                record_id=f"sewers:{arr_id}",
                arr_id=arr_id,
                sewer_proxy_index=s.get("sewer_proxy_index", 0.0),
                sewer_connectivity_multiplier=s.get("sewer_connectivity_multiplier"),
                confidence=s.get("confidence", "low"),
                year_reference=s.get("year_reference", 2025),
                source_dataset_name=s.get("source_dataset_name", ""),
            )

        if "Stations" in evidence_nodes:
            m = evidence_nodes["Stations"]
            tx.run(
                """
                CREATE (n:Stations {
                    record_id: $record_id,
                    arrondissement_id: $arr_id,
                    num_metro_stations: $num_metro_stations,
                    num_rer_stations: $num_rer_stations,
                    num_train_stations: $num_train_stations,
                    num_total_stations: $num_total_stations,
                    stations_per_km2: $stations_per_km2,
                    year_reference: $year_reference,
                    source_dataset_name: $source_dataset_name
                })
                """,
                record_id=f"metro:{arr_id}",
                arr_id=arr_id,
                num_metro_stations=m.get("num_metro_stations", 0),
                num_rer_stations=m.get("num_rer_stations", 0),
                num_train_stations=m.get("num_train_stations", 0),
                num_total_stations=m.get("num_total_stations", 0),
                stations_per_km2=m.get("stations_per_km2", 0.0),
                year_reference=m.get("year_reference", 2025),
                source_dataset_name=m.get("source_dataset_name", ""),
            )

        if "Chantiers" in evidence_nodes:
            ch = evidence_nodes["Chantiers"]
            tx.run(
                """
                CREATE (n:Chantiers {
                    record_id: $record_id,
                    arrondissement_id: $arr_id,
                    travaux_reseau: $travaux_reseau,
                    travaux_voirie: $travaux_voirie,
                    construction_demolition: $construction_demolition,
                    num_active_construction_sites: $num_active_construction_sites,
                    construction_sites_per_km2: $construction_sites_per_km2,
                    year_reference: $year_reference,
                    source_dataset_name: $source_dataset_name
                })
                """,
                record_id=f"construction:{arr_id}",
                arr_id=arr_id,
                travaux_reseau=ch.get("travaux_reseau", 0),
                travaux_voirie=ch.get("travaux_voirie", 0),
                construction_demolition=ch.get("construction_demolition", 0),
                num_active_construction_sites=ch.get("num_active_construction_sites", 0),
                construction_sites_per_km2=ch.get("construction_sites_per_km2", 0.0),
                year_reference=ch.get("year_reference", 2025),
                source_dataset_name=ch.get("source_dataset_name", ""),
            )


def create_relationships(tx, scores: list):
    """Create all relationships per Schema.md §6."""

    # SE_SITUE_DANS: evidence nodes → Arrondissement
    for label in ["Restaurants", "Plaintes", "EspacesVerts", "Egouts", "Stations", "Chantiers"]:
        tx.run(
            f"""
            MATCH (ev:{label}), (a:Arrondissement)
            WHERE ev.arrondissement_id = a.arrondissement_id
            CREATE (ev)-[:SE_SITUE_DANS]->(a)
            """
        )

    # PROPOSE_MESURE: Candidat → MesurePolitique
    tx.run(
        """
        MATCH (c:Candidat), (m:MesurePolitique)
        WHERE m.candidate_id = c.candidate_id
        CREATE (c)-[:PROPOSE_MESURE]->(m)
        """
    )

    # RELEVE_DU_SUJET: MesurePolitique → SujetPolitique
    tx.run(
        """
        MATCH (m:MesurePolitique), (t:SujetPolitique)
        WHERE m.topic_id = t.topic_id
        CREATE (m)-[:RELEVE_DU_SUJET]->(t)
        """
    )

    # EVALUE_LE_SUJET: Candidat → SujetPolitique (with score properties)
    for s in scores:
        tx.run(
            """
            MATCH (c:Candidat {candidate_id: $cid}), (t:SujetPolitique {topic_id: $tid})
            CREATE (c)-[:EVALUE_LE_SUJET {score_label: $score_label, topic_multiplier: $topic_multiplier}]->(t)
            """,
            cid=s["candidate_id"],
            tid=s["topic_id"],
            score_label=s["score_label"],
            topic_multiplier=s["topic_multiplier"],
        )

    # IMPACT_SUR: SujetPolitique → evidence node types (per Schema.md §4.1 mapping)
    for topic_id, evidence_label in TOPIC_TO_EVIDENCE.items():
        tx.run(
            f"""
            MATCH (t:SujetPolitique {{topic_id: $tid}}), (ev:{evidence_label})
            CREATE (t)-[:IMPACT_SUR]->(ev)
            """,
            tid=topic_id,
        )


def main():
    if not NEO4J_PASSWORD:
        logger.error("NEO4J_PASSWORD environment variable is required")
        sys.exit(1)

    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    logger.info("Connected to Neo4j at %s", NEO4J_URI)

    # Load seed data
    arrondissements = load_json("arrondissements_seed.json")
    candidates = load_json("candidates_seed.json")
    topics = load_json("policy_topics_seed.json")
    measures = load_json("candidate_policy_measures_seed.json")
    scores = load_json("candidate_topic_scores_seed.json")
    evidence_index = load_json("evidence_index.json")

    with driver.session() as session:
        # Step 1: Clear graph
        logger.info("Clearing existing graph…")
        session.execute_write(clear_graph)

        # Step 2: Create constraints
        logger.info("Creating constraints…")
        session.execute_write(create_constraints)

        # Step 3: Create nodes
        logger.info("Creating %d arrondissement nodes…", len(arrondissements))
        session.execute_write(sync_arrondissements, arrondissements)

        logger.info("Creating %d candidate nodes…", len(candidates))
        session.execute_write(sync_candidates, candidates)

        logger.info("Creating %d topic nodes…", len(topics))
        session.execute_write(sync_topics, topics)

        logger.info("Creating %d measure nodes…", len(measures))
        session.execute_write(sync_measures, measures)

        logger.info("Creating evidence nodes from evidence_index…")
        session.execute_write(sync_evidence_nodes, evidence_index)

        # Step 4: Create relationships
        logger.info("Creating relationships…")
        session.execute_write(create_relationships, scores)

    # Verify
    with driver.session() as session:
        node_count = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
        rel_count = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
        labels = [r["label"] for r in session.run("CALL db.labels() YIELD label RETURN label")]
        rel_types = [r["relationshipType"] for r in session.run("CALL db.relationshipTypes() YIELD relationshipType RETURN relationshipType")]

    driver.close()

    logger.info("Sync complete!")
    logger.info("  Nodes: %d", node_count)
    logger.info("  Relationships: %d", rel_count)
    logger.info("  Labels: %s", labels)
    logger.info("  Relationship types: %s", rel_types)


if __name__ == "__main__":
    main()
