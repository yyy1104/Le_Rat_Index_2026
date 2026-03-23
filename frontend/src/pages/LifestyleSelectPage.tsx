import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useSimulationState } from '../hooks/useSimulationState'
import RetroLayout from '../components/RetroLayout'
import RetroButton from '../components/RetroButton'

export default function LifestyleSelectPage() {
  const { metadata, candidateId, arrondissementId, lifestyleId, setLifestyleId } = useSimulationState()
  const navigate = useNavigate()
  const [selectedId, setSelectedId] = useState<string | null>(lifestyleId)

  useEffect(() => {
    if (!arrondissementId) navigate(candidateId ? '/arrondissement' : '/', { replace: true })
  }, [candidateId, arrondissementId, navigate])

  if (!metadata) return null

  const LIFESTYLE_ICON_MAP: Record<string, string> = {
    commuter: 'computer.png',
    resident_active: 'resident_actif.png',
    night_owl: 'night_owl.png',
    homebody: 'homebody.png',
  }

  return (
    <RetroLayout>
      <div className="w-full max-w-lg text-center mb-6">
        <h2 className="font-pixel text-[10px] sm:text-xs text-sf-yellow leading-relaxed">
          Quel est votre mode de vie ?
        </h2>
      </div>

      <div className="w-full max-w-lg grid grid-cols-1 sm:grid-cols-2 gap-3">
        {metadata.lifestyles
          .filter((ls) => ls.lifestyle_id !== 'tourist')
          .map((ls) => {
          const perWeek = Math.round(ls.outings_per_year / 52)
          const isActive = selectedId === ls.lifestyle_id
          return (
            <button
              key={ls.lifestyle_id}
              onClick={() => setSelectedId(ls.lifestyle_id)}
              className={`
                text-left p-4 border-3 rounded-sm transition-all duration-150
                bg-sf-deepblue cursor-pointer
                ${isActive
                  ? 'border-sf-red shadow-sf-red'
                  : 'border-sf-blue hover:border-sf-yellow hover:shadow-sf-yellow'
                }
              `}
            >
              {LIFESTYLE_ICON_MAP[ls.lifestyle_id] && (
                <img
                  src={`/lifestyles/${LIFESTYLE_ICON_MAP[ls.lifestyle_id]}`}
                  alt={ls.label_fr}
                  className="w-10 h-10 object-contain mb-2"
                />
              )}
              <div className="font-pixel text-[9px] text-sf-yellow mb-1">{ls.label_fr}</div>
              <div className="text-xs text-gray-300 mb-2">{ls.description_fr}</div>
              <div className="text-[10px] text-sf-gold">{perWeek} sorties par semaine</div>
            </button>
          )
        })}
      </div>

      <div className="w-full max-w-lg mt-4">
        <RetroButton
          className="w-full"
          disabled={!selectedId}
          onClick={() => {
            if (selectedId) {
              setLifestyleId(selectedId)
              navigate('/chargement')
            }
          }}
        >
          Lancer la simulation
        </RetroButton>
      </div>
    </RetroLayout>
  )
}
