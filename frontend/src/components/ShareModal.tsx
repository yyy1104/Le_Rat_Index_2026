import { useEffect, useRef, useState } from 'react'
import html2canvas from 'html2canvas'

interface Props {
  isOpen: boolean
  onClose: () => void
  shareSlug: string
  cardRef: React.RefObject<HTMLDivElement>
}

function wrapText(ctx: CanvasRenderingContext2D, text: string, maxWidth: number): string[] {
  const words = text.split(' ')
  const lines: string[] = []
  let current = ''
  for (const word of words) {
    const test = current ? `${current} ${word}` : word
    if (ctx.measureText(test).width > maxWidth && current) {
      lines.push(current)
      current = word
    } else {
      current = test
    }
  }
  if (current) lines.push(current)
  return lines
}

function downloadBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

export default function ShareModal({ isOpen, onClose, shareSlug, cardRef }: Props) {
  const [copiedShare, setCopiedShare] = useState(false)
  const [copiedLink, setCopiedLink] = useState(false)
  const [loading, setLoading] = useState(false)
  const blobCache = useRef<Blob | null>(null)

  // Reset cache when modal opens
  useEffect(() => {
    if (isOpen) {
      blobCache.current = null
      setCopiedShare(false)
      setCopiedLink(false)
    }
  }, [isOpen])

  if (!isOpen) return null

  const shareUrl = `${window.location.origin}/result/${shareSlug}`
  const appUrl = import.meta.env.VITE_APP_URL || window.location.origin
  const shareText = 'Découvrez combien de rats vous croiserez à Paris ! 🐀'
  const domainText = (() => {
    try {
      return new URL(appUrl).host || window.location.host
    } catch {
      return window.location.host
    }
  })()

  async function getCardBlob(): Promise<Blob> {
    if (blobCache.current) return blobCache.current
    if (!cardRef.current) throw new Error('Card ref not available')

    const canvas = await html2canvas(cardRef.current, { useCORS: true, scale: 2 })
    const blob = await new Promise<Blob>((resolve, reject) => {
      canvas.toBlob((b) => {
        if (b) resolve(b)
        else reject(new Error('Failed to create blob'))
      }, 'image/png')
    })
    blobCache.current = blob
    return blob
  }

  async function getDownloadBlob(): Promise<Blob> {
    if (!cardRef.current) throw new Error('Card ref not available')

    const SCALE = 2
    const SIDE_PAD = 60
    const TITLE_FONT_SIZE = 22
    const DOMAIN_FONT_SIZE = 18
    const LINE_HEIGHT = 44
    const V_PAD = 40
    const BG = '#1a1a6e'
    const FG = '#ffd700'
    const TITLE_TEXT = 'Combien de Rats Selon Mon Candidat à la Mairie'

    const cardCanvas = await html2canvas(cardRef.current, { useCORS: true, scale: SCALE })

    const offscreen = document.createElement('canvas')
    const ctx = offscreen.getContext('2d')!

    const contentWidth = cardCanvas.width + 2 * SIDE_PAD

    // Measure title lines
    ctx.font = `${TITLE_FONT_SIZE}px "Press Start 2P"`
    const titleLines = wrapText(ctx, TITLE_TEXT, contentWidth - 2 * SIDE_PAD)
    const titleBandHeight = V_PAD + titleLines.length * LINE_HEIGHT + V_PAD

    // Measure domain lines
    ctx.font = `${DOMAIN_FONT_SIZE}px "Press Start 2P"`
    const domainLines = wrapText(ctx, domainText, contentWidth - 2 * SIDE_PAD)
    const footerBandHeight = V_PAD + domainLines.length * LINE_HEIGHT + V_PAD

    offscreen.width = contentWidth
    offscreen.height = titleBandHeight + cardCanvas.height + footerBandHeight

    // Background
    ctx.fillStyle = BG
    ctx.fillRect(0, 0, offscreen.width, offscreen.height)

    // Title
    ctx.fillStyle = FG
    ctx.textAlign = 'center'
    ctx.textBaseline = 'top'
    ctx.font = `${TITLE_FONT_SIZE}px "Press Start 2P"`
    titleLines.forEach((line, i) => {
      ctx.fillText(line, offscreen.width / 2, V_PAD + i * LINE_HEIGHT)
    })

    // Card
    ctx.drawImage(cardCanvas, SIDE_PAD, titleBandHeight)

    // Domain
    ctx.font = `${DOMAIN_FONT_SIZE}px "Press Start 2P"`
    const domainY = titleBandHeight + cardCanvas.height + V_PAD
    domainLines.forEach((line, i) => {
      ctx.fillText(line, offscreen.width / 2, domainY + i * LINE_HEIGHT)
    })

    return new Promise<Blob>((resolve, reject) => {
      offscreen.toBlob((b) => {
        if (b) resolve(b)
        else reject(new Error('Failed to create blob'))
      }, 'image/png')
    })
  }

  function canNativeShare(): boolean {
    return typeof navigator.share === 'function' && typeof navigator.canShare === 'function'
  }

  async function tryNativeShareWithImage(text: string, url: string) {
    const blob = await getCardBlob()
    const file = new File([blob], 'mon-score-rats.png', { type: 'image/png' })

    if (canNativeShare() && navigator.canShare({ files: [file] })) {
      await navigator.share({ files: [file], text, url })
      return true
    }
    return false
  }

  async function withLoading(fn: () => Promise<void>) {
    setLoading(true)
    try {
      await fn()
    } catch (err) {
      // User cancelled share or other non-critical error
      console.warn('Share action failed:', err)
    } finally {
      setLoading(false)
    }
  }

  async function handleShareImage() {
    await withLoading(async () => {
      const shared = await tryNativeShareWithImage(shareText, shareUrl)
      if (!shared) {
        await navigator.clipboard.writeText(shareUrl)
        setCopiedShare(true)
        setTimeout(() => setCopiedShare(false), 2000)
      }
    })
  }

  async function handleAppLink() {
    await withLoading(async () => {
      await navigator.clipboard.writeText(appUrl)
      setCopiedLink(true)
      setTimeout(() => setCopiedLink(false), 2000)
    })
  }

  async function handleDownload() {
    await withLoading(async () => {
      const blob = await getDownloadBlob()
      downloadBlob(blob, 'mon-score-rats.png')
    })
  }

  const options = [
    { label: copiedShare ? 'Copié !' : 'Partager l\'image', onClick: handleShareImage },
    { label: copiedLink ? 'Copié !' : 'Copier le lien', onClick: handleAppLink },
    { label: 'Télécharger le résultat', onClick: handleDownload },
  ]

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70" onClick={onClose}>
      <div
        className="border-3 border-sf-yellow bg-sf-deepblue rounded-sm p-6 w-full max-w-xs space-y-3"
        onClick={(e) => e.stopPropagation()}
      >
        <h3 className="font-pixel text-[10px] text-sf-yellow text-center mb-4">Partager</h3>
        {options.map((opt) => (
          <button
            key={opt.label}
            onClick={opt.onClick}
            disabled={loading}
            className="w-full py-3 px-4 border-3 border-sf-blue bg-sf-black rounded-sm text-sm text-sf-yellow hover:border-sf-yellow hover:shadow-sf-yellow transition-all disabled:opacity-50 disabled:cursor-wait"
          >
            {opt.label}
          </button>
        ))}
        {loading && (
          <div className="text-center text-[10px] text-gray-400">Génération de l'image…</div>
        )}
        <button
          onClick={onClose}
          className="w-full py-2 text-xs text-gray-500 hover:text-gray-300 transition-colors mt-2"
        >
          Fermer
        </button>
      </div>
    </div>
  )
}
