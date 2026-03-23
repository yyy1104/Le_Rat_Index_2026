import { useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { useSimulationState } from '../hooks/useSimulationState'
import { simulate } from '../api/client'
import RetroLayout from '../components/RetroLayout'

export default function LoadingPage() {
  const { candidateId, arrondissementId, lifestyleId, setSimulationResult } = useSimulationState()
  const navigate = useNavigate()
  const started = useRef(false)

  useEffect(() => {
    if (!candidateId || !arrondissementId || !lifestyleId) {
      navigate('/', { replace: true })
      return
    }

    if (started.current) return
    started.current = true

    const minDelay = new Promise((r) => setTimeout(r, 5000))

    Promise.all([
      simulate({
        candidate_id: candidateId,
        arrondissement_id: arrondissementId,
        lifestyle_id: lifestyleId,
      }),
      minDelay,
    ])
      .then(([result]) => {
        setSimulationResult(result)
        navigate('/resultat', { replace: true })
      })
      .catch(() => {
        navigate('/', { replace: true })
      })
  }, [candidateId, arrondissementId, lifestyleId, navigate, setSimulationResult])

  return (
    <RetroLayout>
      <div className="flex flex-col items-center gap-8">
        <video
          src="/rat-loading.mp4"
          autoPlay
          loop
          muted
          playsInline
          className="w-64 sm:w-80"
        />
        <p className="font-pixel text-[10px] sm:text-xs text-sf-yellow">
          Simulation ratologique en cours…
        </p>
      </div>
    </RetroLayout>
  )
}
