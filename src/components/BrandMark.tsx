type BrandMarkProps = {
  withWordmark?: boolean
}

export function BrandMark({ withWordmark = true }: BrandMarkProps) {
  return (
    <span className="brand-mark">
      <svg viewBox="0 0 32 32" fill="none" aria-hidden="true">
        <rect width="32" height="32" rx="8" fill="#0F3D3A" />
        <path
          d="M8 20.5L13.5 12L18 17.5L24 9"
          stroke="#C8F26B"
          strokeWidth="2.4"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <circle cx="24" cy="9" r="2" fill="#F0C75E" />
      </svg>
      {withWordmark ? 'Cashline' : null}
    </span>
  )
}
