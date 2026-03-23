from pydantic import BaseModel
from typing import Optional


class ArrondissementSeed(BaseModel):
    arrondissement_id: str
    number: int
    name_fr: str
    area_km2: float
    label_short: str


class DistrictFactorSeed(BaseModel):
    factor_id: str
    arrondissement_id: str
    factor_type: str
    factor_label_fr: str
    raw_value: float
    raw_unit: str
    normalized_value: float
    multiplier: float
    source_dataset_name: str


class LifestyleProfileSeed(BaseModel):
    lifestyle_id: str
    label_en: str
    label_fr: str
    outings_per_year: int
    exposure_multiplier: float
    peak_hours: list[int]
    description_fr: str


class CandidateSeed(BaseModel):
    candidate_id: str
    name: str
    party: str
    party_short: str
    campaign_url: str
    primary_press_url: str = ""
    color_hex: str
    policy_multiplier_overall: float
    notes: str = ""


class PolicyTopicSeed(BaseModel):
    topic_id: str
    label_en: str
    label_fr: str
    graph_label_fr: str
    affects_dimension: Optional[str] = None
    why_it_matters: str


class CandidatePolicyMeasureSeed(BaseModel):
    measure_id: str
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


class CandidateTopicScoreSeed(BaseModel):
    score_id: str
    candidate_id: str
    topic_id: str
    score_label: str
    topic_multiplier: float
    scoring_rationale: str
    evidence_count: int
    collected_at: str
