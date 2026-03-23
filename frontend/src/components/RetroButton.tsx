import type { ButtonHTMLAttributes } from 'react'

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary'
}

export default function RetroButton({ variant = 'primary', className = '', children, ...props }: Props) {
  const base = variant === 'primary' ? 'retro-btn-primary' : 'retro-btn-secondary'
  return (
    <button className={`${base} ${className}`} {...props}>
      {children}
    </button>
  )
}
