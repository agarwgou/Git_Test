import {
  summarizeInventory,
  summarizePayables,
  summarizeReceivables,
  type InventoryLot,
  type Payable,
  type Receivable,
} from '../lib/finance'
import { formatMoney, formatPct } from '../lib/format'

type Props = {
  receivables: Receivable[]
  payables: Payable[]
  inventory: InventoryLot[]
  costOfCapital: number
}

export function TradeWorkingCapital({
  receivables,
  payables,
  inventory,
  costOfCapital,
}: Props) {
  const ar = summarizeReceivables(receivables)
  const ap = summarizePayables(payables, costOfCapital)
  const inv = summarizeInventory(inventory)
  const maxBucket = Math.max(...Object.values(ar.buckets), 1)

  return (
    <section className="section" id="trade">
      <div className="section-head">
        <h2>Trade working capital</h2>
        <p>
          Receivables aging, payable discount decisions, and excess inventory —
          the three places trade capital usually hides.
        </p>
      </div>

      <div className="metric-strip">
        <div className="metric">
          <span className="metric-label">Trade receivables</span>
          <div className="metric-value">{formatMoney(ar.total, true)}</div>
          <div className="metric-note negative">
            Overdue {formatMoney(ar.overdue, true)}
          </div>
        </div>
        <div className="metric">
          <span className="metric-label">Trade payables</span>
          <div className="metric-value">{formatMoney(ap.total, true)}</div>
          <div className="metric-note">
            Discount opportunity {formatMoney(ap.discountOpportunity, true)}
          </div>
        </div>
        <div className="metric">
          <span className="metric-label">Inventory book</span>
          <div className="metric-value">{formatMoney(inv.total, true)}</div>
          <div className="metric-note negative">
            Excess ~{formatMoney(inv.excess, true)}
          </div>
        </div>
        <div className="metric">
          <span className="metric-label">Recommended discounts</span>
          <div className="metric-value">{formatMoney(ap.recommendedCapture, true)}</div>
          <div className="metric-note positive">
            Where APR beats {formatPct(costOfCapital)} capital cost
          </div>
        </div>
      </div>

      <div className="grid-3">
        <div className="panel panel-pad">
          <h3>AR aging</h3>
          <div className="aging-bars">
            {(Object.entries(ar.buckets) as [keyof typeof ar.buckets, number][]).map(
              ([bucket, amount]) => (
                <div className="aging-row" key={bucket}>
                  <span>{bucket}</span>
                  <div className="aging-track">
                    <div
                      className={`aging-fill${bucket === 'current' ? '' : ' late'}`}
                      style={{ width: `${(amount / maxBucket) * 100}%` }}
                    />
                  </div>
                  <span className="num">{formatMoney(amount, true)}</span>
                </div>
              ),
            )}
          </div>
          <div className="table-wrap" style={{ marginTop: '1rem' }}>
            <table>
              <thead>
                <tr>
                  <th>Customer</th>
                  <th className="num">Amount</th>
                  <th className="num">Days</th>
                </tr>
              </thead>
              <tbody>
                {receivables.map((r) => (
                  <tr key={r.id}>
                    <td>{r.counterparty}</td>
                    <td className="num">{formatMoney(r.amount)}</td>
                    <td className="num">{r.daysOutstanding}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="panel panel-pad">
          <h3>AP discount desk</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Supplier</th>
                  <th className="num">APR</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {ap.decisions.map((p) => (
                  <tr key={p.id}>
                    <td>
                      {p.counterparty}
                      <div className="account-meta">
                        {p.earlyDiscountPct > 0
                          ? `${p.earlyDiscountPct}/${p.earlyDiscountDays} net ${p.termsDays}`
                          : `Net ${p.termsDays}`}
                      </div>
                    </td>
                    <td className="num">
                      {p.earlyDiscountPct > 0 ? formatPct(p.apr, 0) : '—'}
                    </td>
                    <td>
                      {p.earlyDiscountPct === 0 ? (
                        <span className="badge badge-skip">Hold to term</span>
                      ) : p.take ? (
                        <span className="badge badge-take">
                          Take · save {formatMoney(p.savings, true)}
                        </span>
                      ) : (
                        <span className="badge badge-skip">Skip discount</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="panel panel-pad">
          <h3>Inventory heat</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>SKU</th>
                  <th className="num">DOH</th>
                  <th className="num">Target</th>
                </tr>
              </thead>
              <tbody>
                {inventory.map((lot) => {
                  const over = lot.daysOnHand - lot.targetDays
                  return (
                    <tr key={lot.id}>
                      <td>
                        {lot.sku}
                        <div className="account-meta">{formatMoney(lot.value)}</div>
                      </td>
                      <td className="num">{lot.daysOnHand}d</td>
                      <td className="num">
                        {lot.targetDays}d
                        {over > 0 ? (
                          <div className="account-meta" style={{ color: 'var(--coral)' }}>
                            +{over}d excess
                          </div>
                        ) : (
                          <div className="account-meta">on target</div>
                        )}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  )
}
