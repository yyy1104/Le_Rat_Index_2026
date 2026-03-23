export interface CandidateMetadata {
  candidate_id: string
  name: string
  party: string
  party_short: string
  campaign_url: string
  primary_press_url?: string
  color_hex: string
  policy_multiplier_overall: number
  notes: string
}

export interface LifestyleMetadata {
  lifestyle_id: string
  label_en: string
  label_fr: string
  outings_per_year: number
  exposure_multiplier: number
  peak_hours: number[]
  description_fr: string
}

export interface ArrondissementMetadata {
  arrondissement_id: string
  number: number
  name_fr: string
  area_km2: number
  label_short: string
}

export interface FormulaMetadata {
  base_rate: number
  risk_thresholds: Record<string, number>
  factor_descriptions: Record<string, string>
}

export interface MetadataResponse {
  candidates: CandidateMetadata[]
  lifestyles: LifestyleMetadata[]
  arrondissements: ArrondissementMetadata[]
  formula_metadata: FormulaMetadata
}

export interface SimulateRequest {
  candidate_id: string
  arrondissement_id: string
  lifestyle_id: string
}

export interface FormulaBreakdown {
  O: number
  base_rate: number
  F: number
  R: number
  H: number
  S: number
  M: number
  X: number
  E: number
  C: number
}

export interface SimulateResponse {
  annual_rat_encounters: number
  encounter_probability_per_outing: number
  base_urban_risk: number
  candidate_policy_multiplier: number
  formula_breakdown: FormulaBreakdown
  risk_level: string
  share_slug: string
}

export interface TopicScoreDetail {
  topic_id: string
  topic_label_fr: string
  score_label: string
  topic_multiplier: number
  scoring_rationale: string
  evidence_count: number
}

export interface PolicyMeasureDetail {
  measure_id: string
  topic_id: string
  description_fr: string
  source_type: string
  source_url: string
  publish_date?: string
  evidence_status: string
  confidence: string
  evidence_quote?: string
  score_delta?: number
  topic_multiplier: number
}

export interface CandidateExplanationResponse {
  candidate_id: string
  name: string
  party: string
  party_short: string
  campaign_url: string
  primary_press_url?: string
  color_hex: string
  policy_multiplier_overall: number
  notes: string
  topic_scores: TopicScoreDetail[]
  measures: PolicyMeasureDetail[]
  source: string
}

export interface FactorDetail {
  factor_type: string
  factor_label_fr: string
  raw_value: number
  raw_unit: string
  normalized_value: number
  multiplier: number
  source_dataset_name: string
}

export interface ArrondissementExplanationResponse {
  arrondissement_id: string
  number: number
  name_fr: string
  area_km2: number
  factors: FactorDetail[]
  composite_multiplier: number
  source: string
}

export interface GraphNode {
  id: string
  label: string
  node_type: string
  properties: Record<string, unknown>
}

export interface GraphEdge {
  source: string
  target: string
  relation: string
}

export interface SubgraphResponse {
  nodes: GraphNode[]
  edges: GraphEdge[]
  source: string
}

export type RiskLevel = 'faible' | 'modéré' | 'élevé' | 'très élevé'
