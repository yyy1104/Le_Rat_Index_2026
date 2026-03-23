from pydantic import BaseModel
from typing import Optional


class SimulateRequest(BaseModel):
    candidate_id: str
    arrondissement_id: str
    lifestyle_id: str


class FormulaBreakdown(BaseModel):
    O: int  # outings per year
    base_rate: float  # 0.02
    F: float  # food_density
    R: float  # observed_pressure
    H: float  # shelter_habitat
    S: float  # sewer_connectivity
    M: float  # metro_connectivity
    X: float  # construction_disruption
    E: float  # exposure (lifestyle)
    C: float  # candidate policy multiplier


class SimulateResponse(BaseModel):
    annual_rat_encounters: float
    encounter_probability_per_outing: float
    base_urban_risk: float
    candidate_policy_multiplier: float
    formula_breakdown: FormulaBreakdown
    risk_level: str
    share_slug: str


class CandidateMetadata(BaseModel):
    candidate_id: str
    name: str
    party: str
    party_short: str
    campaign_url: str
    primary_press_url: Optional[str] = None
    color_hex: str
    policy_multiplier_overall: float
    notes: str = ""


class LifestyleMetadata(BaseModel):
    lifestyle_id: str
    label_en: str
    label_fr: str
    outings_per_year: int
    exposure_multiplier: float
    peak_hours: list[int]
    description_fr: str


class ArrondissementMetadata(BaseModel):
    arrondissement_id: str
    number: int
    name_fr: str
    area_km2: float
    label_short: str


class FormulaMetadata(BaseModel):
    base_rate: float
    risk_thresholds: dict[str, float]
    factor_descriptions: dict[str, str]


class MetadataResponse(BaseModel):
    candidates: list[CandidateMetadata]
    lifestyles: list[LifestyleMetadata]
    arrondissements: list[ArrondissementMetadata]
    formula_metadata: FormulaMetadata


class TopicScoreDetail(BaseModel):
    topic_id: str
    topic_label_fr: str
    score_label: str
    topic_multiplier: float
    scoring_rationale: str
    evidence_count: int


class PolicyMeasureDetail(BaseModel):
    measure_id: str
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


class CandidateExplanationResponse(BaseModel):
    candidate_id: str
    name: str
    party: str
    party_short: str
    campaign_url: str
    primary_press_url: Optional[str] = None
    color_hex: str
    policy_multiplier_overall: float
    notes: str = ""
    topic_scores: list[TopicScoreDetail]
    measures: list[PolicyMeasureDetail]
    source: str  # "neo4j" or "local"


class FactorDetail(BaseModel):
    factor_type: str
    factor_label_fr: str
    raw_value: float
    raw_unit: str
    normalized_value: float
    multiplier: float
    source_dataset_name: str


class ArrondissementExplanationResponse(BaseModel):
    arrondissement_id: str
    number: int
    name_fr: str
    area_km2: float
    factors: list[FactorDetail]
    composite_multiplier: float
    source: str  # "neo4j" or "local"


class GraphNode(BaseModel):
    id: str
    label: str
    node_type: str
    properties: dict


class GraphEdge(BaseModel):
    source: str
    target: str
    relation: str


class SubgraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    source: str
