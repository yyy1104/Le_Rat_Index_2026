import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useSimulationState } from '../hooks/useSimulationState'
import RetroLayout from '../components/RetroLayout'
import RetroButton from '../components/RetroButton'

export default function ArrondissementSelectPage() {
  const { metadata, candidateId, arrondissementId, setArrondissementId } = useSimulationState()
  const navigate = useNavigate()
  const [selected, setSelected] = useState(arrondissementId ?? '')

  useEffect(() => {
    if (!candidateId) navigate('/', { replace: true })
  }, [candidateId, navigate])

  function handleConfirm() {
    if (!selected) return
    setArrondissementId(selected)
    navigate('/mode-de-vie')
  }

  if (!metadata) return null

  return (
    <RetroLayout>
      <div className="w-full max-w-md text-center mb-8">
        <h2 className="font-pixel text-[10px] sm:text-xs text-sf-yellow leading-relaxed">
          Choisissez votre arrondissement
        </h2>
      </div>

      <div className="w-full max-w-md space-y-6">
        <label className="block">
          <span className="font-pixel text-[8px] text-sf-gold mb-2 block">Arrondissement</span>
          <select
            value={selected}
            onChange={(e) => setSelected(e.target.value)}
            className="w-full bg-sf-deepblue border-3 border-sf-yellow text-sf-yellow rounded-sm px-4 py-3 text-sm focus:outline-none focus:shadow-sf-yellow appearance-none cursor-pointer"
          >
            <option value="" disabled>— Sélectionner —</option>
            {metadata.arrondissements.map((a) => (
              <option key={a.arrondissement_id} value={a.arrondissement_id}>
                {a.name_fr}
              </option>
            ))}
          </select>
        </label>

        <RetroButton onClick={handleConfirm} disabled={!selected} className="w-full disabled:opacity-40">
          Confirmer
        </RetroButton>
      </div>
    </RetroLayout>
  )
}
