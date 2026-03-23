import { useNavigate } from 'react-router-dom'
import RetroLayout from '../components/RetroLayout'
import RetroButton from '../components/RetroButton'
import GraphPanel from '../components/GraphPanel'

export default function GraphPage() {
  const navigate = useNavigate()

  return (
    <RetroLayout>
      <div className="w-full max-w-3xl mx-auto px-4 space-y-4 self-start">
        <GraphPanel depth={1} />

        <div className="flex justify-center">
          <RetroButton variant="secondary" onClick={() => navigate('/resultat')}>
            Retour
          </RetroButton>
        </div>

        <div className="mt-4 text-[9px] leading-relaxed text-gray-500 text-center px-2">
          Ce projet citoyen non officiel n'est affilié à aucun parti politique ni candidat. Les données présentées sont indicatives et non scientifiques.
        </div>
      </div>
    </RetroLayout>
  )
}
