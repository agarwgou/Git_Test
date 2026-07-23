export function Hero() {
  return (
    <section className="hero" id="top" aria-labelledby="hero-brand">
      <div className="hero-atmosphere" aria-hidden="true" />
      <div className="hero-content">
        <h1 className="hero-brand" id="hero-brand">
          Cashline
        </h1>
        <p className="hero-line">Cash & trade working capital, tuned for liquidity.</p>
        <p className="hero-support">
          See surplus cash, shorten the conversion cycle, and decide which trade
          discounts are worth taking — in one workspace.
        </p>
        <div className="cta-row">
          <a className="btn btn-primary" href="#liquidity">
            Open workspace
          </a>
          <a className="btn btn-ghost" href="#optimize">
            Run an optimization
          </a>
        </div>
      </div>
    </section>
  )
}
