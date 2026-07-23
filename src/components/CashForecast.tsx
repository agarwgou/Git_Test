import { forecastNet, type CashFlowWeek } from '../lib/finance'
import { formatMoney } from '../lib/format'

type Props = {
  weeks: CashFlowWeek[]
  openingCash: number
}

export function CashForecast({ weeks, openingCash }: Props) {
  const series = forecastNet(weeks)
  const peakAbs = Math.max(
    ...series.flatMap((w) => [w.inflows, w.outflows]),
    1,
  )
  const ending = openingCash + (series.at(-1)?.cumulative ?? 0)
  const trough =
    openingCash +
    Math.min(...series.map((w) => w.cumulative), 0)
  const net8w = series.reduce((s, w) => s + w.net, 0)

  return (
    <section className="section" id="forecast">
      <div className="section-head">
        <h2>Eight-week cash forecast</h2>
        <p>
          Projected operating inflows and outflows so you can see funding gaps
          before they hit the bank account.
        </p>
      </div>

      <div className="metric-strip">
        <div className="metric">
          <span className="metric-label">Opening cash</span>
          <div className="metric-value">{formatMoney(openingCash, true)}</div>
        </div>
        <div className="metric">
          <span className="metric-label">8-week net</span>
          <div className="metric-value">{formatMoney(net8w, true)}</div>
          <div className={`metric-note ${net8w >= 0 ? 'positive' : 'negative'}`}>
            Cumulative operating cash
          </div>
        </div>
        <div className="metric">
          <span className="metric-label">Projected ending</span>
          <div className="metric-value">{formatMoney(ending, true)}</div>
        </div>
        <div className="metric">
          <span className="metric-label">Lowest point</span>
          <div className="metric-value">{formatMoney(trough, true)}</div>
          <div className="metric-note">Intra-horizon trough</div>
        </div>
      </div>

      <div className="panel panel-pad">
        <h3>Weekly flows</h3>
        <div className="chart" role="img" aria-label="Weekly cash inflows and outflows chart">
          {series.map((w) => (
            <div className="bar-col" key={w.week}>
              <div className="bar-stack">
                <div
                  className="bar bar-in"
                  style={{ height: `${(w.inflows / peakAbs) * 100}%` }}
                  title={`Inflows ${formatMoney(w.inflows)}`}
                />
                <div
                  className="bar bar-out"
                  style={{ height: `${(w.outflows / peakAbs) * 100}%` }}
                  title={`Outflows ${formatMoney(w.outflows)}`}
                />
              </div>
              <div className="bar-label">{w.week}</div>
              <div className="bar-net">{formatMoney(w.net, true)}</div>
            </div>
          ))}
        </div>
        <div className="legend">
          <span>
            <i className="in" /> Inflows
          </span>
          <span>
            <i className="out" /> Outflows
          </span>
        </div>
      </div>
    </section>
  )
}
