import type { ReactNode } from 'react'

interface Props {
  children: ReactNode
}

export default function RetroLayout({ children }: Props) {
  return (
    <div className="min-h-screen bg-sf-black flex flex-col scanlines">
      <header className="border-b-3 border-sf-blue px-4 py-3 flex items-center justify-center">
        <h1 className="font-pixel text-sf-yellow text-xs sm:text-sm tracking-wider">
          Le Rat Index 2026
        </h1>
      </header>
      <main className="flex-1 flex flex-col items-center justify-center px-4 py-6">
        {children}
      </main>
    </div>
  )
}
