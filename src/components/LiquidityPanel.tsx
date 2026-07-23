import {
  accountPosition,
  type CashAccount,
} from '../lib/finance'
import { formatMoney } from '../lib/format'

type Props = {
  accounts: CashAccount[]
  totalUsd: number
  surplusUsd: number
  deficitUsd: number
}

export function LiquidityPanel({
  accounts,
  totalUsd,
  surplusUsd,
  deficitUsd,
}: Props) {
  const netDeployable = surplusUsd - deficitUsd

  const transfers = accounts
    .map((a) => ({ account: a, pos: accountPosition(a) }))
    .filter((x) => x.pos.status !== 'optimal')
    .map(({ account, pos }) => {
      if (pos.status === 'surplus') {
        return {
          title: `Sweep ${formatMoney(pos.actionable)} from ${account.name}`,
          detail: `Balance sits above the ${formatMoney(pos.maxUsd)} target band. Move surplus into yield or cover sister-entity deficits.`,
        }
      }
      return {
        title: `Fund ${formatMoney(pos.actionable)} into ${account.name}`,
        detail: `Below the ${formatMoney(pos.minUsd)} minimum. Cover from surplus entities or short-term facilities.`,
      }
    })

  return (
    <section className="section" id="liquidity">
      <div className="section-head">
        <h2>Liquidity command</h2>
        <p>
          Consolidated cash across entities, with target bands that flag surplus
          to deploy and deficits to fund.
        </p>
      </div>

      <div className="metric-strip">
        <div className="metric">
          <span className="metric-label">Cash on hand</span>
          <div className="metric-value">{formatMoney(totalUsd, true)}</div>
          <div className="metric-note">USD equivalent across 4 accounts</div>
        </div>
        <div className="metric">
          <span className="metric-label">Surplus vs band</span>
          <div className="metric-value">{formatMoney(surplusUsd, true)}</div>
          <div className="metric-note positive">Available to sweep or invest</div>
        </div>
        <div className="metric">
          <span className="metric-label">Deficit vs band</span>
          <div className="metric-value">{formatMoney(deficitUsd, true)}</div>
          <div className="metric-note negative">Needs funding or delayed payables</div>
        </div>
        <div className="metric">
          <span className="metric-label">Net deployable</span>
          <div className="metric-value">{formatMoney(netDeployable, true)}</div>
          <div className={`metric-note ${netDeployable >= 0 ? 'positive' : 'negative'}`}>
            After intra-group balancing
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="panel panel-pad">
          <h3>Account positions</h3>
          <div className="account-list">
            {accounts.map((account) => {
              const pos = accountPosition(account)
              return (
                <div className="account-row" key={account.id}>
                  <div>
                    <div className="account-name">{account.name}</div>
                    <div className="account-meta">
                      {account.entity} · {account.currency}
                    </div>
                  </div>
                  <div className="account-balance">
                    {account.currency}{' '}
                    {account.balance.toLocaleString('en-US')}
                    <div className="account-meta">{formatMoney(pos.usd)} USD</div>
                  </div>
                  <span className={`status-pill status-${pos.status}`}>
                    {pos.status}
                    {pos.status !== 'optimal'
                      ? ` · ${formatMoney(pos.actionable, true)}`
                      : ''}
                  </span>
                </div>
              )
            })}
          </div>
        </div>

        <div className="panel panel-pad">
          <h3>Suggested cash moves</h3>
          <div className="transfer-list">
            {transfers.length === 0 ? (
              <div className="transfer-item">
                <strong>All accounts inside target bands</strong>
                <span>No immediate sweeps required. Recheck after the next forecast week.</span>
              </div>
            ) : (
              transfers.map((t) => (
                <div className="transfer-item" key={t.title}>
                  <strong>{t.title}</strong>
                  <span>{t.detail}</span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
