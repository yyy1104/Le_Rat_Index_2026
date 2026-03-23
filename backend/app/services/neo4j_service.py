import logging
from typing import Optional

logger = logging.getLogger(__name__)

try:
    from neo4j import AsyncGraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False
    logger.warning("neo4j driver not installed; Neo4j features disabled")


class Neo4jService:
    def __init__(self, uri: str, user: str, password: str):
        self._uri = uri
        self._user = user
        self._password = password
        self._driver = None
        self._available = False

    async def connect(self) -> bool:
        if not NEO4J_AVAILABLE or not self._uri:
            self._available = False
            return False
        try:
            self._driver = AsyncGraphDatabase.driver(
                self._uri, auth=(self._user, self._password)
            )
            await self._driver.verify_connectivity()
            self._available = True
            logger.info("Neo4j connection established")
            return True
        except Exception as exc:
            logger.warning("Neo4j connection failed: %s", exc)
            self._available = False
            return False

    async def close(self) -> None:
        if self._driver:
            await self._driver.close()
            self._driver = None
            self._available = False

    @property
    def available(self) -> bool:
        return self._available

    async def get_candidate_explanation(self, candidate_id: str) -> Optional[dict]:
        if not self._available or self._driver is None:
            return None
        try:
            async with self._driver.session() as session:
                result = await session.run(
                    """
                    MATCH (c:Candidat {candidate_id: $cid})
                    OPTIONAL MATCH (c)-[ev:EVALUE_LE_SUJET]->(t:SujetPolitique)
                    OPTIONAL MATCH (c)-[:PROPOSE_MESURE]->(m:MesurePolitique)-[:RELEVE_DU_SUJET]->(t)
                    RETURN c, ev, t, collect(m) AS measures
                    """,
                    cid=candidate_id,
                )
                records = [r async for r in result]
                if not records:
                    return None
                return {"records": records}
        except Exception as exc:
            logger.warning("Neo4j get_candidate_explanation failed: %s", exc)
            return None

    async def get_arrondissement_explanation(self, arr_id: str) -> Optional[dict]:
        if not self._available or self._driver is None:
            return None
        try:
            async with self._driver.session() as session:
                result = await session.run(
                    """
                    MATCH (a:Arrondissement {arrondissement_id: $aid})
                    OPTIONAL MATCH (ev)-[:SE_SITUE_DANS]->(a)
                    RETURN a, collect(ev) AS evidence_nodes
                    """,
                    aid=arr_id,
                )
                records = [r async for r in result]
                if not records:
                    return None
                return {"records": records}
        except Exception as exc:
            logger.warning("Neo4j get_arrondissement_explanation failed: %s", exc)
            return None

    async def get_subgraph(
        self, entity_ids: list[str], depth: int = 1
    ) -> Optional[dict]:
        if not self._available or self._driver is None:
            return None
        try:
            async with self._driver.session() as session:
                if entity_ids:
                    result = await session.run(
                        """
                        MATCH (n)
                        WHERE n.candidate_id IN $ids
                           OR n.arrondissement_id IN $ids
                           OR n.topic_id IN $ids
                           OR n.measure_id IN $ids
                           OR n.record_id IN $ids
                        WITH collect(n) AS starts
                        UNWIND starts AS s
                        MATCH path = (s)-[*1..$depth]-(connected)
                        WITH starts + collect(connected) AS allNodes,
                             [r IN collect(relationships(path)) | r] AS allRels
                        UNWIND allNodes AS node
                        WITH collect(DISTINCT node) AS nodes
                        MATCH (a)-[r]->(b) WHERE a IN nodes AND b IN nodes
                        RETURN collect(DISTINCT {
                            source: CASE
                              WHEN 'Candidat' IN labels(a) THEN a.candidate_id
                              WHEN 'Arrondissement' IN labels(a) THEN a.arrondissement_id
                              WHEN 'SujetPolitique' IN labels(a) THEN a.topic_id
                              WHEN 'MesurePolitique' IN labels(a) THEN a.measure_id
                              ELSE coalesce(a.record_id, toString(elementId(a)))
                            END,
                            target: CASE
                              WHEN 'Candidat' IN labels(b) THEN b.candidate_id
                              WHEN 'Arrondissement' IN labels(b) THEN b.arrondissement_id
                              WHEN 'SujetPolitique' IN labels(b) THEN b.topic_id
                              WHEN 'MesurePolitique' IN labels(b) THEN b.measure_id
                              ELSE coalesce(b.record_id, toString(elementId(b)))
                            END,
                            relation: type(r),
                            source_labels: labels(a),
                            target_labels: labels(b),
                            source_props: properties(a),
                            target_props: properties(b)
                        }) AS edges,
                        nodes
                        """,
                        ids=entity_ids,
                        depth=depth,
                    )
                else:
                    result = await session.run(
                        """
                        MATCH (a)-[r]->(b)
                        WITH collect(DISTINCT a) + collect(DISTINCT b) AS allNodes,
                             collect({
                                source: CASE
                                  WHEN 'Candidat' IN labels(a) THEN a.candidate_id
                                  WHEN 'Arrondissement' IN labels(a) THEN a.arrondissement_id
                                  WHEN 'SujetPolitique' IN labels(a) THEN a.topic_id
                                  WHEN 'MesurePolitique' IN labels(a) THEN a.measure_id
                                  ELSE coalesce(a.record_id, toString(elementId(a)))
                                END,
                                target: CASE
                                  WHEN 'Candidat' IN labels(b) THEN b.candidate_id
                                  WHEN 'Arrondissement' IN labels(b) THEN b.arrondissement_id
                                  WHEN 'SujetPolitique' IN labels(b) THEN b.topic_id
                                  WHEN 'MesurePolitique' IN labels(b) THEN b.measure_id
                                  ELSE coalesce(b.record_id, toString(elementId(b)))
                                END,
                                relation: type(r),
                                source_labels: labels(a),
                                target_labels: labels(b),
                                source_props: properties(a),
                                target_props: properties(b)
                             }) AS edges
                        RETURN edges, allNodes AS nodes
                        """
                    )
                records = [r async for r in result]
                if not records:
                    return None

                record = records[0]
                raw_edges = record.get("edges", [])
                raw_nodes = record.get("nodes", [])

                nodes = []
                seen_ids = set()
                for n in raw_nodes:
                    props = dict(n) if hasattr(n, 'items') else {}
                    node_labels = list(n.labels) if hasattr(n, 'labels') else []
                    node_type = node_labels[0] if node_labels else "unknown"

                    # Label-aware primary key selection
                    node_id = None
                    if "Candidat" in node_labels:
                        node_id = props.get("candidate_id")
                    elif "Arrondissement" in node_labels:
                        node_id = props.get("arrondissement_id")
                    elif "SujetPolitique" in node_labels:
                        node_id = props.get("topic_id")
                    elif "MesurePolitique" in node_labels:
                        node_id = props.get("measure_id")

                    if not node_id:
                        node_id = props.get("record_id") or str(n.element_id if hasattr(n, 'element_id') else n.id)

                    if node_id not in seen_ids:
                        seen_ids.add(node_id)
                        nodes.append({
                            "id": node_id,
                            "label": props.get("candidate_name") or props.get("name_fr") or props.get("label_fr") or props.get("graph_label_fr") or props.get("description_fr") or node_id,
                            "node_type": node_type,
                            "properties": props,
                        })

                edges = []
                for e in raw_edges:
                    e_dict = dict(e) if hasattr(e, 'items') else e
                    edges.append({
                        "source": str(e_dict.get("source", "")),
                        "target": str(e_dict.get("target", "")),
                        "relation": e_dict.get("relation", ""),
                    })

                return {"nodes": nodes, "edges": edges}
        except Exception as exc:
            logger.warning("Neo4j get_subgraph failed: %s", exc)
            return None


neo4j_service: Optional[Neo4jService] = None


def get_neo4j_service() -> Optional[Neo4jService]:
    return neo4j_service


def init_neo4j_service(uri: str, user: str, password: str) -> Neo4jService:
    global neo4j_service
    neo4j_service = Neo4jService(uri=uri, user=user, password=password)
    return neo4j_service
