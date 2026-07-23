import { useMemo, useState } from 'react'
import './App.css'
import { CashCyclePanel } from './components/CashCyclePanel'
import { CashForecast } from './components/CashForecast'
import { Hero } from './components/Hero'
import { LiquidityPanel } from './components/LiquidityPanel'
import { OptimizationLab } from './components/OptimizationLab'
import { TopNav } from './components/TopNav'
import { TradeWorkingCapital } from './components/TradeWorkingCapital'
import {
  accountPosition,
  type OptimizationLevers,
} from './lib/finance'
import {
  BASE_WC,
  SAMPLE_ACCOUNTS,
  SAMPLE_FORECAST,
  SAMPLE_INVENTORY,
  SAMPLE_PAYABLES,
  SAMPLE_RECEIVABLES,
} from './lib/sampleData'

const INITIAL_LEVERS: OptimizationLevers = {
  dsoImprovement: 6,
  dioImprovement: 5,
  dpoExtension: 4,
  discountCaptureRate: 100,
}

export default function App() {
  const [levers, setLevers] = useState<OptimizationLevers>(INITIAL_LEVERS)
  const accounts = SAMPLE_ACCOUNTS

  const liquidity = useMemo(() => {
    let totalUsd = 0
    let surplusUsd = 0
    let deficitUsd = 0
    for (const account of accounts) {
      const pos = accountPosition(account)
      totalUsd += pos.usd
      if (pos.status === 'surplus') surplusUsd += pos.actionable
      if (pos.status === 'deficit') deficitUsd += pos.actionable
    }
    return { totalUsd, surplusUsd, deficitUsd }
  }, [accounts])

  return (
    <div className="app-shell">
      <TopNav />
      <Hero />
      <main>
        <LiquidityPanel
          accounts={accounts}
          totalUsd={liquidity.totalUsd}
          surplusUsd={liquidity.surplusUsd}
          deficitUsd={liquidity.deficitUsd}
        />
        <CashForecast weeks={SAMPLE_FORECAST} openingCash={liquidity.totalUsd} />
        <CashCyclePanel base={BASE_WC} levers={levers} onChange={setLevers} />
        <TradeWorkingCapital
          receivables={SAMPLE_RECEIVABLES}
          payables={SAMPLE_PAYABLES}
          inventory={SAMPLE_INVENTORY}
          costOfCapital={BASE_WC.costOfCapital}
        />
        <OptimizationLab
          base={BASE_WC}
          levers={levers}
          receivables={SAMPLE_RECEIVABLES}
          payables={SAMPLE_PAYABLES}
          inventory={SAMPLE_INVENTORY}
        />
      </main>
      <footer className="footer">
        <strong>Cashline</strong> — demo workspace for cash management and trade
        working-capital optimization. Figures are illustrative sample data.
      </footer>
    </div>
  )
}
