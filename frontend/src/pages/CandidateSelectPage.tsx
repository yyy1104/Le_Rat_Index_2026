import { useNavigate } from 'react-router-dom'
import { useSimulationState } from '../hooks/useSimulationState'
import { useIsMobile } from '../hooks/useIsMobile'
import RetroLayout from '../components/RetroLayout'
import CandidateCard from '../components/CandidateCard'

export default function CandidateSelectPage() {
  const { metadata, metadataLoading, metadataError, candidateId, setCandidateId } = useSimulationState()
  const navigate = useNavigate()
  const isMobile = useIsMobile()

  function handleSelect(id: string) {
    setCandidateId(id)
    if (isMobile) {
      setTimeout(() => navigate('/arrondissement'), 350)
    } else {
      navigate('/arrondissement')
    }
  }

  return (
    <RetroLayout>
      <div className="w-full max-w-lg text-center mb-6">
        <h2 className="font-pixel text-[10px] sm:text-xs text-sf-yellow leading-relaxed">
          Choisissez votre candidat
        </h2>
        <p className="text-gray-400 text-sm mt-2">
          Combien de rats allez-vous croiser selon votre candidat ?
        </p>
      </div>

      {metadataLoading && (
        <div className="text-sf-yellow pulse-sf font-pixel text-[10px]">Chargement…</div>
      )}

      {metadataError && (
        <div className="text-sf-red text-sm">{metadataError}</div>
      )}

      {metadata && (
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 sm:gap-4 w-full max-w-lg">
          {metadata.candidates.map((c) => (
            <CandidateCard
              key={c.candidate_id}
              candidate={c}
              isSelected={candidateId === c.candidate_id}
              onClick={() => handleSelect(c.candidate_id)}
            />
          ))}
        </div>
      )}
    </RetroLayout>
  )
}
