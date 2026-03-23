from pydantic import BaseModel
from typing import Optional


class GraphNodeBase(BaseModel):
    node_id: str
    node_type: str
    label_fr: str


class ArrondissementNode(GraphNodeBase):
    number: int
    area_km2: float
    name_fr: str


class FacteurSimulationNode(GraphNodeBase):
    factor_type: str


class CandidatNode(GraphNodeBase):
    name: str
    party: str
    party_short: str
    campaign_url: str
    primary_press_url: str
    color_hex: str
    policy_multiplier_overall: float
    notes: str


class SujetPolitiqueNode(GraphNodeBase):
    label_en: str
    affects_dimension: Optional[str] = None
    why_it_matters: str


class MesurePolitiqueNode(GraphNodeBase):
    candidate_id: str
    topic_id: str
    description_fr: str
    source_type: str
    source_url: str
    publish_date: Optional[str] = None
    evidence_status: str
    confidence: str
    evidence_quote: Optional[str] = None
    score_delta: Optional[float] = None
    topic_multiplier: float


class EvidenceNode(GraphNodeBase):
    arrondissement_id: str
    factor_type: str
    factor_label_fr: str
    raw_value: float
    raw_unit: str
    normalized_value: float
    multiplier: float
    source_dataset_name: str


class SourceNode(GraphNodeBase):
    source_url: str
    source_type: Optional[str] = None
    publish_date: Optional[str] = None


class GraphEdgeModel(BaseModel):
    source_id: str
    target_id: str
    relation_type: str
    properties: dict = {}
