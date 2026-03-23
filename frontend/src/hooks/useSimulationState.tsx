import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { fetchMetadata } from '../api/client'
import type { MetadataResponse, SimulateResponse } from '../types'

interface SimulationState {
  candidateId: string | null
  arrondissementId: string | null
  lifestyleId: string | null
  simulationResult: SimulateResponse | null
  metadata: MetadataResponse | null
  metadataLoading: boolean
  metadataError: string | null
  setCandidateId: (id: string) => void
  setArrondissementId: (id: string) => void
  setLifestyleId: (id: string) => void
  setSimulationResult: (result: SimulateResponse) => void
  reset: () => void
}

const SimulationContext = createContext<SimulationState | null>(null)

const STORAGE_KEY = 'rat-sim-state'

function loadFromStorage(): { candidateId: string | null; arrondissementId: string | null; lifestyleId: string | null } {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY)
    if (raw) return JSON.parse(raw)
  } catch { /* ignore */ }
  return { candidateId: null, arrondissementId: null, lifestyleId: null }
}

function saveToStorage(candidateId: string | null, arrondissementId: string | null, lifestyleId: string | null) {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify({ candidateId, arrondissementId, lifestyleId }))
  } catch { /* ignore */ }
}

export function SimulationProvider({ children }: { children: ReactNode }) {
  const stored = loadFromStorage()
  const [candidateId, setCandidateId] = useState<string | null>(stored.candidateId)
  const [arrondissementId, setArrondissementId] = useState<string | null>(stored.arrondissementId)
  const [lifestyleId, setLifestyleId] = useState<string | null>(stored.lifestyleId)
  const [simulationResult, setSimulationResult] = useState<SimulateResponse | null>(null)
  const [metadata, setMetadata] = useState<MetadataResponse | null>(null)
  const [metadataLoading, setMetadataLoading] = useState(true)
  const [metadataError, setMetadataError] = useState<string | null>(null)

  useEffect(() => {
    fetchMetadata()
      .then(setMetadata)
      .catch((e) => setMetadataError(e.message))
      .finally(() => setMetadataLoading(false))
  }, [])

  useEffect(() => {
    saveToStorage(candidateId, arrondissementId, lifestyleId)
  }, [candidateId, arrondissementId, lifestyleId])

  function reset() {
    setCandidateId(null)
    setArrondissementId(null)
    setLifestyleId(null)
    setSimulationResult(null)
    sessionStorage.removeItem(STORAGE_KEY)
  }

  return (
    <SimulationContext.Provider
      value={{
        candidateId, arrondissementId, lifestyleId, simulationResult,
        metadata, metadataLoading, metadataError,
        setCandidateId, setArrondissementId, setLifestyleId, setSimulationResult, reset,
      }}
    >
      {children}
    </SimulationContext.Provider>
  )
}

export function useSimulationState() {
  const ctx = useContext(SimulationContext)
  if (!ctx) throw new Error('useSimulationState must be used within SimulationProvider')
  return ctx
}
