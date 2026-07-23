# Cashline

Interactive workspace for **cash management** and **trade working capital optimization**.

## What it does

- **Liquidity command** — consolidate multi-currency cash, flag surplus/deficit vs target bands, suggest sweeps
- **8-week cash forecast** — inflows, outflows, ending cash, and trough visibility
- **Cash conversion cycle** — tune DSO / DIO / DPO levers and see cash released + carry cost saved
- **Trade WC desk** — AR aging, AP early-payment discount APR decisions, inventory excess heat
- **Optimization playbook** — ranked dollar-sized actions combining the above

## Run locally

```bash
npm install
npm run dev
```

Build for production:

```bash
npm run build
npm run preview
```

## Stack

Vite · React · TypeScript — calculations live in `src/lib/finance.ts` with demo data in `src/lib/sampleData.ts`.
