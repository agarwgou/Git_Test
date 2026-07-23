import { BrandMark } from './BrandMark'

export function TopNav() {
  return (
    <header className="top-nav">
      <a href="#top" aria-label="Cashline home">
        <BrandMark />
      </a>
      <nav className="nav-links" aria-label="Sections">
        <a href="#liquidity">Liquidity</a>
        <a href="#forecast">Forecast</a>
        <a href="#cycle">Cash cycle</a>
        <a href="#trade">Trade WC</a>
        <a href="#optimize">Optimize</a>
      </nav>
    </header>
  )
}
