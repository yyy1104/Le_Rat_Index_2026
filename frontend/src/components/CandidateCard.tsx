import type { CandidateMetadata } from '../types'

const IMAGE_MAP: Record<string, string> = {
  emmanuel_gregoire: 'sprite_4.png',
  rachida_dati: 'dati_128.png',
  pierre_yves_bournazel: 'pierre_pix.png',
  sophia_chikirou: 'sophia_pix.png',
  thierry_mariani: 'thiery_128.png',
  sarah_knafo: 'sarah_pix.png',
}

interface Props {
  candidate: CandidateMetadata
  isSelected: boolean
  onClick?: () => void
  size?: 'full' | 'compact'
}

export default function CandidateCard({ candidate, isSelected, onClick, size = 'full' }: Props) {
  const img = IMAGE_MAP[candidate.candidate_id] ?? 'sprite_4.png'

  if (size === 'compact') {
    return (
      <div className="flex items-center gap-3">
        <img
          src={`/candidates/${img}`}
          alt={candidate.name}
          className="w-12 h-12 object-cover rounded-sm border-2 border-sf-blue"
          style={{ imageRendering: 'pixelated' }}
        />
        <div>
          <div className="font-pixel text-[10px] text-sf-yellow">{candidate.name}</div>
          <div className="text-xs text-gray-400">{candidate.party_short}</div>
        </div>
      </div>
    )
  }

  return (
    <button
      onClick={onClick}
      className={`
        flex flex-col items-center gap-2 p-3 border-3 rounded-sm transition-all duration-150
        bg-sf-deepblue cursor-pointer
        ${isSelected
          ? 'border-sf-red shadow-sf-red'
          : 'border-sf-blue hover:border-sf-yellow hover:shadow-sf-yellow'
        }
      `}
    >
      <img
        src={`/candidates/${img}`}
        alt={candidate.name}
        className="w-16 h-16 sm:w-20 sm:h-20 object-cover rounded-sm"
        style={{ imageRendering: 'pixelated' }}
      />
      <span className="font-pixel text-[8px] sm:text-[10px] text-sf-yellow text-center leading-relaxed min-h-[2.5rem] flex items-center justify-center">
        {(() => {
          const spaceIdx = candidate.name.indexOf(' ')
          if (spaceIdx === -1) return candidate.name
          return <>{candidate.name.slice(0, spaceIdx)}<br />{candidate.name.slice(spaceIdx + 1)}</>
        })()}
      </span>
      <span className="text-[10px] text-gray-400">{candidate.party}</span>
    </button>
  )
}
