export type Currency = 'USD' | 'EUR' | 'GBP' | 'SGD'

export type CashAccount = {
  id: string
  name: string
  entity: string
  currency: Currency
  balance: number
  targetMin: number
  targetMax: number
}

export type CashFlowWeek = {
  week: string
  inflows: number
  outflows: number
}

export type Receivable = {
  id: string
  counterparty: string
  amount: number
  daysOutstanding: number
  termsDays: number
}

export type Payable = {
  id: string
  counterparty: string
  amount: number
  daysUntilDue: number
  termsDays: number
  earlyDiscountPct: number
  earlyDiscountDays: number
}

export type InventoryLot = {
  id: string
  sku: string
  value: number
  daysOnHand: number
  targetDays: number
}

export type WorkingCapitalInputs = {
  revenue: number
  cogs: number
  dso: number
  dio: number
  dpo: number
  costOfCapital: number
}

export type OptimizationLevers = {
  dsoImprovement: number
  dioImprovement: number
  dpoExtension: number
  discountCaptureRate: number
}

export const FX_TO_USD: Record<Currency, number> = {
  USD: 1,
  EUR: 1.08,
  GBP: 1.27,
  SGD: 0.74,
}

export function toUsd(amount: number, currency: Currency): number {
  return amount * FX_TO_USD[currency]
}

export function cashConversionCycle(dso: number, dio: number, dpo: number): number {
  return dso + dio - dpo
}

export function daysToCash(
  annualFlow: number,
  days: number,
): number {
  if (annualFlow <= 0) return 0
  return (annualFlow / 365) * days
}

export function workingCapitalValue(inputs: WorkingCapitalInputs): {
  ar: number
  inventory: number
  ap: number
  nwc: number
  ccc: number
  capitalTied: number
  annualCarryCost: number
} {
  const ar = daysToCash(inputs.revenue, inputs.dso)
  const inventory = daysToCash(inputs.cogs, inputs.dio)
  const ap = daysToCash(inputs.cogs, inputs.dpo)
  const nwc = ar + inventory - ap
  const ccc = cashConversionCycle(inputs.dso, inputs.dio, inputs.dpo)
  return {
    ar,
    inventory,
    ap,
    nwc,
    ccc,
    capitalTied: nwc,
    annualCarryCost: nwc * (inputs.costOfCapital / 100),
  }
}

/** Approximate APR of a trade discount (e.g. 2/10 net 30). */
export function discountImpliedApr(
  discountPct: number,
  discountDays: number,
  netDays: number,
): number {
  if (discountPct <= 0 || discountPct >= 100) return 0
  const period = Math.max(1, netDays - discountDays)
  return (discountPct / (100 - discountPct)) * (365 / period) * 100
}

export function shouldTakeDiscount(
  discountPct: number,
  discountDays: number,
  netDays: number,
  costOfCapital: number,
): { take: boolean; apr: number; edge: number } {
  const apr = discountImpliedApr(discountPct, discountDays, netDays)
  return {
    take: apr > costOfCapital,
    apr,
    edge: apr - costOfCapital,
  }
}

export function optimizeScenario(
  base: WorkingCapitalInputs,
  levers: OptimizationLevers,
) {
  const optimized: WorkingCapitalInputs = {
    ...base,
    dso: Math.max(5, base.dso - levers.dsoImprovement),
    dio: Math.max(5, base.dio - levers.dioImprovement),
    dpo: base.dpo + levers.dpoExtension,
  }
  const before = workingCapitalValue(base)
  const after = workingCapitalValue(optimized)
  const cashReleased = before.nwc - after.nwc
  const carrySaved = before.annualCarryCost - after.annualCarryCost

  return {
    before,
    after,
    optimized,
    cashReleased,
    carrySaved,
    cccDelta: before.ccc - after.ccc,
  }
}

export function accountPosition(account: CashAccount) {
  const usd = toUsd(account.balance, account.currency)
  const minUsd = toUsd(account.targetMin, account.currency)
  const maxUsd = toUsd(account.targetMax, account.currency)
  let status: 'surplus' | 'deficit' | 'optimal' = 'optimal'
  let actionable = 0
  if (usd > maxUsd) {
    status = 'surplus'
    actionable = usd - maxUsd
  } else if (usd < minUsd) {
    status = 'deficit'
    actionable = minUsd - usd
  }
  return { usd, minUsd, maxUsd, status, actionable }
}

export function forecastNet(weeks: CashFlowWeek[]) {
  return weeks.map((w, i) => {
    const net = w.inflows - w.outflows
    const cumulative = weeks
      .slice(0, i + 1)
      .reduce((sum, x) => sum + (x.inflows - x.outflows), 0)
    return { ...w, net, cumulative }
  })
}

export function agingBucket(days: number): 'current' | '1-30' | '31-60' | '61+' {
  if (days <= 0) return 'current'
  if (days <= 30) return '1-30'
  if (days <= 60) return '31-60'
  return '61+'
}

export function summarizeReceivables(items: Receivable[]) {
  const buckets = { current: 0, '1-30': 0, '31-60': 0, '61+': 0 }
  let overdue = 0
  let total = 0
  for (const r of items) {
    total += r.amount
    const pastDue = Math.max(0, r.daysOutstanding - r.termsDays)
    const bucket = agingBucket(pastDue)
    buckets[bucket] += r.amount
    if (pastDue > 0) overdue += r.amount
  }
  return { total, overdue, buckets }
}

export function summarizePayables(items: Payable[], costOfCapital: number) {
  let total = 0
  let discountOpportunity = 0
  let recommendedCapture = 0
  const decisions = items.map((p) => {
    total += p.amount
    const decision = shouldTakeDiscount(
      p.earlyDiscountPct,
      p.earlyDiscountDays,
      p.termsDays,
      costOfCapital,
    )
    const savings = decision.take
      ? p.amount * (p.earlyDiscountPct / 100)
      : 0
    if (p.earlyDiscountPct > 0) {
      discountOpportunity += p.amount * (p.earlyDiscountPct / 100)
    }
    if (decision.take) recommendedCapture += savings
    return { ...p, ...decision, savings }
  })
  return { total, discountOpportunity, recommendedCapture, decisions }
}

export function summarizeInventory(items: InventoryLot[]) {
  let total = 0
  let excess = 0
  for (const lot of items) {
    total += lot.value
    if (lot.daysOnHand > lot.targetDays) {
      const excessDays = lot.daysOnHand - lot.targetDays
      excess += lot.value * (excessDays / Math.max(lot.daysOnHand, 1))
    }
  }
  return { total, excess }
}
