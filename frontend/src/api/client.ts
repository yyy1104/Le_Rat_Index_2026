import type {
  MetadataResponse,
  SimulateRequest,
  SimulateResponse,
  CandidateExplanationResponse,
  ArrondissementExplanationResponse,
  SubgraphResponse,
} from '../types'

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ''

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    const text = await res.text().catch(() => res.statusText)
    throw new Error(`${res.status} ${text}`)
  }
  return res.json() as Promise<T>
}

export function fetchMetadata(): Promise<MetadataResponse> {
  return fetchJson('/api/metadata')
}

export function simulate(req: SimulateRequest): Promise<SimulateResponse> {
  return fetchJson('/api/simulate', {
    method: 'POST',
    body: JSON.stringify(req),
  })
}

export function explainCandidate(id: string): Promise<CandidateExplanationResponse> {
  return fetchJson(`/api/explain/candidate/${encodeURIComponent(id)}`)
}

export function explainArrondissement(id: string): Promise<ArrondissementExplanationResponse> {
  return fetchJson(`/api/explain/arrondissement/${encodeURIComponent(id)}`)
}

export function fetchSubgraph(entityIds: string[], depth = 1): Promise<SubgraphResponse> {
  const params = new URLSearchParams()
  entityIds.forEach((id) => params.append('entity_ids', id))
  params.set('depth', String(depth))
  return fetchJson(`/api/graph/subgraph?${params.toString()}`)
}
