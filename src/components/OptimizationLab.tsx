import {
  optimizeScenario,
  summarizeInventory,
  summarizePayables,
  summarizeReceivables,
  type InventoryLot,
  type OptimizationLevers,
  type Payable,
  type Receivable,
  type WorkingCapitalInputs,
} from '../lib/finance'
import { formatDays, formatMoney, formatPct } from '../lib/format'

type Props = {
  base: WorkingCapitalInputs
  levers: OptimizationLevers
  receivables: Receivable[]
  payables: Payable[]
  inventory: InventoryLot[]
}

export function OptimizationLab({
  base,
  levers,
  receivables,
  payables,
  inventory,
}: Props) {
  const scenario = optimizeScenario(base, levers)
  const ar = summarizeReceivables(receivables)
  const ap = summarizePayables(payables, base.costOfCapital)
  const inv = summarizeInventory(inventory)

  const collectionPush = ar.overdue * 0.65
  const inventoryRelease = inv.excess * 0.8
  const discountNet = ap.recommendedCapture
  const totalUnlocked =
    scenario.cashReleased + collectionPush + inventoryRelease - discountNet

  const actions = [
    {
      title: 'Accelerate overdue collections',
      impact: collectionPush,
      detail: `Target ${formatMoney(ar.overdue, true)} past-due AR; assume 65% recoverable in 30 days via dunning and credit holds.`,
    },
    {
      title: 'Right-size slow-moving stock',
      impact: inventoryRelease,
      detail: `Trim ~${formatMoney(inv.excess, true)} excess DOH through promos, SKU rationalization, and tighter replenishment.`,
    },
    {
      title: 'Capture high-APR trade discounts',
      impact: discountNet,
      detail: `Pay early where implied APR exceeds ${formatPct(base.costOfCapital)} cost of capital — net cash out now, larger carry savings later.`,
    },
    {
      title: 'Structural CCC reset',
      impact: scenario.cashReleased,
      detail: `Lock in −${formatDays(scenario.cccDelta)} cash cycle via terms, collections SLA, and inventory turns.`,
    },
  ].sort((a, b) => b.impact - a.impact)

  return (
    <section className="section" id="optimize">
      <div className="section-head">
        <h2>Optimization playbook</h2>
        <p>
          A ranked set of cash actions combining liquidity sweeps, trade terms,
          and working-capital levers — sized in dollars, not just days.
        </p>
      </div>

      <div className="metric-strip">
        <div className="metric">
          <span className="metric-label">Total unlock potential</span>
          <div className="metric-value">{formatMoney(totalUnlocked, true)}</div>
          <div className="metric-note positive">Blended structural + tactical</div>
        </div>
        <div className="metric">
          <span className="metric-label">CCC improvement</span>
          <div className="metric-value">−{formatDays(scenario.cccDelta)}</div>
          <div className="metric-note">
            {formatDays(scenario.before.ccc)} → {formatDays(scenario.after.ccc)}
          </div>
        </div>
        <div className="metric">
          <span className="metric-label">Carry cost avoided</span>
          <div className="metric-value">{formatMoney(scenario.carrySaved, true)}</div>
          <div className="metric-note">Annualized at {formatPct(base.costOfCapital)}</div>
        </div>
        <div className="metric">
          <span className="metric-label">Discount NPV edge</span>
          <div className="metric-value">{formatMoney(discountNet, true)}</div>
          <div className="metric-note">Immediate capture recommended</div>
        </div>
      </div>

      <div className="panel panel-pad">
        <h3>Ranked cash actions</h3>
        <div className="transfer-list">
          {actions.map((action, index) => (
            <div className="transfer-item" key={action.title}>
              <strong>
                {index + 1}. {action.title}
                <span style={{ float: 'right', color: 'var(--moss)' }}>
                  {formatMoney(action.impact, true)}
                </span>
              </strong>
              <span>{action.detail}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
