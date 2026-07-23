import type {
  CashAccount,
  CashFlowWeek,
  InventoryLot,
  Payable,
  Receivable,
  WorkingCapitalInputs,
} from './finance'

export const SAMPLE_ACCOUNTS: CashAccount[] = [
  {
    id: 'op-usd',
    name: 'Operating USD',
    entity: 'Cashline Holdings',
    currency: 'USD',
    balance: 4_850_000,
    targetMin: 2_000_000,
    targetMax: 4_000_000,
  },
  {
    id: 'op-eur',
    name: 'Operating EUR',
    entity: 'Cashline EU',
    currency: 'EUR',
    balance: 1_120_000,
    targetMin: 800_000,
    targetMax: 1_500_000,
  },
  {
    id: 'op-gbp',
    name: 'Operating GBP',
    entity: 'Cashline UK',
    currency: 'GBP',
    balance: 420_000,
    targetMin: 500_000,
    targetMax: 900_000,
  },
  {
    id: 'trade-sgd',
    name: 'Trade Settlement SGD',
    entity: 'Cashline APAC',
    currency: 'SGD',
    balance: 2_640_000,
    targetMin: 1_000_000,
    targetMax: 2_200_000,
  },
]

export const SAMPLE_FORECAST: CashFlowWeek[] = [
  { week: 'W1', inflows: 2_100_000, outflows: 1_650_000 },
  { week: 'W2', inflows: 1_800_000, outflows: 2_050_000 },
  { week: 'W3', inflows: 2_450_000, outflows: 1_900_000 },
  { week: 'W4', inflows: 1_950_000, outflows: 2_200_000 },
  { week: 'W5', inflows: 2_700_000, outflows: 1_800_000 },
  { week: 'W6', inflows: 2_050_000, outflows: 2_150_000 },
  { week: 'W7', inflows: 2_300_000, outflows: 1_750_000 },
  { week: 'W8', inflows: 1_700_000, outflows: 2_400_000 },
]

export const SAMPLE_RECEIVABLES: Receivable[] = [
  { id: 'ar1', counterparty: 'Northwind Retail', amount: 820_000, daysOutstanding: 28, termsDays: 30 },
  { id: 'ar2', counterparty: 'Atlas Distributors', amount: 640_000, daysOutstanding: 47, termsDays: 45 },
  { id: 'ar3', counterparty: 'Brightline Co', amount: 390_000, daysOutstanding: 62, termsDays: 30 },
  { id: 'ar4', counterparty: 'Harbor Foods', amount: 510_000, daysOutstanding: 18, termsDays: 30 },
  { id: 'ar5', counterparty: 'Summit Logistics', amount: 275_000, daysOutstanding: 74, termsDays: 45 },
  { id: 'ar6', counterparty: 'Cedar Markets', amount: 455_000, daysOutstanding: 35, termsDays: 30 },
]

export const SAMPLE_PAYABLES: Payable[] = [
  {
    id: 'ap1',
    counterparty: 'Pacific Packaging',
    amount: 380_000,
    daysUntilDue: 12,
    termsDays: 30,
    earlyDiscountPct: 2,
    earlyDiscountDays: 10,
  },
  {
    id: 'ap2',
    counterparty: 'Kinetic Components',
    amount: 520_000,
    daysUntilDue: 22,
    termsDays: 45,
    earlyDiscountPct: 1.5,
    earlyDiscountDays: 15,
  },
  {
    id: 'ap3',
    counterparty: 'Verde Materials',
    amount: 210_000,
    daysUntilDue: 8,
    termsDays: 30,
    earlyDiscountPct: 0,
    earlyDiscountDays: 0,
  },
  {
    id: 'ap4',
    counterparty: 'Orbit Freight',
    amount: 145_000,
    daysUntilDue: 5,
    termsDays: 15,
    earlyDiscountPct: 1,
    earlyDiscountDays: 5,
  },
  {
    id: 'ap5',
    counterparty: 'Lumen Chemicals',
    amount: 690_000,
    daysUntilDue: 28,
    termsDays: 60,
    earlyDiscountPct: 2.5,
    earlyDiscountDays: 20,
  },
]

export const SAMPLE_INVENTORY: InventoryLot[] = [
  { id: 'inv1', sku: 'Finished goods — Core', value: 1_850_000, daysOnHand: 52, targetDays: 40 },
  { id: 'inv2', sku: 'Raw materials — Resin', value: 720_000, daysOnHand: 38, targetDays: 35 },
  { id: 'inv3', sku: 'WIP — Assembly', value: 410_000, daysOnHand: 18, targetDays: 20 },
  { id: 'inv4', sku: 'Spare parts buffer', value: 265_000, daysOnHand: 95, targetDays: 45 },
]

export const BASE_WC: WorkingCapitalInputs = {
  revenue: 48_000_000,
  cogs: 29_500_000,
  dso: 42,
  dio: 48,
  dpo: 35,
  costOfCapital: 8.5,
}
