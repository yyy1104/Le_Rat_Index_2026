import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { fetchMetadata, simulate } from '../api/client'
import type { MetadataResponse, SimulateResponse, CandidateMetadata, ArrondissementMetadata, LifestyleMetadata } from '../types'
import RetroLayout from '../components/RetroLayout'
import RetroButton from '../components/RetroButton'
import CandidateCard from '../components/CandidateCard'

function decodeSlug(slug: string): { c: string; a: string; l: string } | null {
  try {
    const padded = slug + '=='.slice(0, (4 - (slug.length % 4)) % 4)
    const json = atob(padded.replace(/-/g, '+').replace(/_/g, '/'))
    return JSON.parse(json)
  } catch {
    return null
  }
}

export default function SharedResultPage() {
  const { slug } = useParams<{ slug: string }>()
  const navigate = useNavigate()
  const [result, setResult] = useState<SimulateResponse | null>(null)
  const [candidate, setCandidate] = useState<CandidateMetadata | null>(null)
  const [arrondissement, setArrondissement] = useState<ArrondissementMetadata | null>(null)
  const [lifestyle, setLifestyle] = useState<LifestyleMetadata | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!slug) return

    fetchMetadata()
      .then(async (meta: MetadataResponse) => {
        const params = decodeSlug(slug)
        if (!params) throw new Error('Lien invalide')

        const cand = meta.candidates.find((c) => c.candidate_id === params.c)
        const arr = meta.arrondissements.find((a) => a.arrondissement_id === params.a)
        const ls = meta.lifestyles.find((l) => l.lifestyle_id === params.l)
        if (!cand) throw new Error('Candidat introuvable')

        setCandidate(cand)
        setArrondissement(arr ?? null)
        setLifestyle(ls ?? null)

        const res = await simulate({
          candidate_id: params.c,
          arrondissement_id: params.a,
          lifestyle_id: params.l,
        })
        setResult(res)
      })
      .catch((e) => setError(e.message))
  }, [slug])

  if (error) {
    return (
      <RetroLayout>
        <div className="text-sf-red text-sm mb-4">{error}</div>
        <RetroButton onClick={() => navigate('/')}>Retour</RetroButton>
      </RetroLayout>
    )
  }

  if (!result || !candidate) {
    return (
      <RetroLayout>
        <div className="text-sf-yellow font-pixel text-[10px] pulse-sf">Chargement du résultat…</div>
      </RetroLayout>
    )
  }

  return (
    <RetroLayout>
      <div className="w-full max-w-md">
        <div className="border-3 border-sf-blue bg-sf-deepblue rounded-sm p-6 text-center space-y-4">
          <div className="font-pixel text-[8px] text-gray-400 mb-2">Résultat partagé</div>

          <div className="font-pixel text-3xl sm:text-4xl text-sf-yellow">
            {Math.round(result.annual_rat_encounters)}
          </div>
          <div className="text-sm text-gray-300">rencontres de rats par an</div>

          {arrondissement && (
            <div className="text-xs text-gray-400">{arrondissement.name_fr}</div>
          )}
          {lifestyle && (
            <div className="text-xs text-gray-400">{lifestyle.label_fr}</div>
          )}

          <div className="border-t border-sf-blue pt-4 flex justify-center">
            <CandidateCard candidate={candidate} isSelected={false} size="compact" />
          </div>
        </div>

        <div className="mt-6">
          <RetroButton onClick={() => navigate('/')} className="w-full">
            Faire ma simulation
          </RetroButton>
        </div>
      </div>
    </RetroLayout>
  )
}
