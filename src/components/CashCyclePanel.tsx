import {
  optimizeScenario,
  type OptimizationLevers,
  type WorkingCapitalInputs,
} from '../lib/finance'
import { formatDays, formatMoney, formatPct } from '../lib/format'

type Props = {
  base: WorkingCapitalInputs
  levers: OptimizationLevers
  onChange: (next: OptimizationLevers) => void
}

export function CashCyclePanel({ base, levers, onChange }: Props) {
  const result = optimizeScenario(base, levers)
  const maxCcc = Math.max(result.before.ccc, result.after.ccc, 1)

  return (
    <section className="section" id="cycle">
      <div className="section-head">
        <h2>Cash conversion cycle</h2>
        <p>
          Pull days sales outstanding, inventory, and payables into one cycle —
          then stress the levers that free cash.
        </p>
      </div>

      <div className="grid-2">
        <div className="panel panel-pad">
          <h3>Optimization levers</h3>
          <div className="controls">
            <div className="control">
              <label>
                <span>Collect faster (cut DSO)</span>
                <span>{formatDays(levers.dsoImprovement)}</span>
              </label>
              <input
                type="range"
                min={0}
                max={20}
                step={1}
                value={levers.dsoImprovement}
                onChange={(e) =>
                  onChange({ ...levers, dsoImprovement: Number(e.target.value) })
                }
              />
            </div>
            <div className="control">
              <label>
                <span>Turn inventory faster (cut DIO)</span>
                <span>{formatDays(levers.dioImprovement)}</span>
              </label>
              <input
                type="range"
                min={0}
                max={20}
                step={1}
                value={levers.dioImprovement}
                onChange={(e) =>
                  onChange({ ...levers, dioImprovement: Number(e.target.value) })
                }
              />
            </div>
            <div className="control">
              <label>
                <span>Extend supplier terms (raise DPO)</span>
                <span>{formatDays(levers.dpoExtension)}</span>
              </label>
              <input
                type="range"
                min={0}
                max={20}
                step={1}
                value={levers.dpoExtension}
                onChange={(e) =>
                  onChange({ ...levers, dpoExtension: Number(e.target.value) })
                }
              />
            </div>
            <div className="control">
              <label htmlFor="wacc">
                <span>Cost of capital</span>
                <span>{formatPct(base.costOfCapital)}</span>
              </label>
              <input
                id="wacc"
                type="number"
                min={1}
                max={25}
                step={0.1}
                value={base.costOfCapital}
                readOnly
                aria-readonly="true"
              />
            </div>
          </div>
        </div>

        <div className="panel panel-pad">
          <h3>Cycle impact</h3>
          <div className="ccc-visual">
            <div>
              <div className="metric-label">Current CCC</div>
              <div className="ccc-track" aria-hidden="true">
                <div
                  className="ccc-fill"
                  style={{ width: `${(result.before.ccc / maxCcc) * 100}%` }}
                />
              </div>
              <div className="metric-note">{formatDays(result.before.ccc)}</div>
            </div>
            <div>
              <div className="metric-label">Optimized CCC</div>
              <div className="ccc-track" aria-hidden="true">
                <div
                  className="ccc-fill"
                  style={{ width: `${(result.after.ccc / maxCcc) * 100}%` }}
                />
              </div>
              <div className="metric-note positive">
                {formatDays(result.after.ccc)} · −{formatDays(result.cccDelta)}
              </div>
            </div>
          </div>

          <div className="ccc-compare" style={{ marginTop: '1.1rem' }}>
            <div className="compare-box">
              <div className="label">Cash released</div>
              <div className="value">{formatMoney(result.cashReleased, true)}</div>
              <ul>
                <li>AR {formatMoney(result.before.ar, true)} → {formatMoney(result.after.ar, true)}</li>
                <li>Inv {formatMoney(result.before.inventory, true)} → {formatMoney(result.after.inventory, true)}</li>
                <li>AP {formatMoney(result.before.ap, true)} → {formatMoney(result.after.ap, true)}</li>
              </ul>
            </div>
            <div className="compare-box">
              <div className="label">Annual carry saved</div>
              <div className="value">{formatMoney(result.carrySaved, true)}</div>
              <ul>
                <li>NWC {formatMoney(result.before.nwc, true)} → {formatMoney(result.after.nwc, true)}</li>
                <li>DSO {formatDays(base.dso)} → {formatDays(result.optimized.dso)}</li>
                <li>DIO {formatDays(base.dio)} → {formatDays(result.optimized.dio)} · DPO {formatDays(base.dpo)} → {formatDays(result.optimized.dpo)}</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
