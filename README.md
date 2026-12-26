<picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="art/hero-mobile-dark.svg">
    <source media="(max-width: 600px)" srcset="art/hero-mobile-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="art/hero-dark.svg">
    <img src="art/hero-light.svg" width="860" alt="AURA. A trading agent that has to prove every trade before it is allowed to place one. 26 checks before every order. A balance made of dots with a coin on one side and a heavier shield on the other.">
</picture>

# AURA

An autonomous spot trading agent for OKX, built for the Agentic Trading Hackathon 2026 (OKX TR). It looks for one good entry among liquid USDT pairs, lets a language model argue against it, and leaves the last word to fixed rules. When something is unclear, it does nothing and says why.

<img src="docs/pipeline.jpg" width="860" alt="AURA dashboard: BTC-USDT is selected over ETH-USDT, seven of nine steps ran and the risk step rejected the trade because the spread was too wide">

<img src="docs/risk.jpg" width="424" alt="Market Critic with a counter-argument beside the pre-trade risk certificate that ends in entry rejected"> <img src="docs/evidence.jpg" width="424" alt="Trace of exchange tool calls and the decision record, ending with execution not called">

*One idea followed from the market to the decision; here risk said no. Bottom row: the critic's objection and the record of every reason. This is the real dashboard with the sample data of the test suite; no real account, trade or result is shown.*

> **Careful:** this software can place real orders. It starts in demo mode and is not financial advice. No profit has been shown or is claimed.

## What it does

- Picks up to 12 liquid USDT pairs a day and scores each one from 0 to 100.
- Asks a language model for a second opinion. The model sees one chosen candidate; it cannot pick a pair, set a size or send an order.
- Runs 26 checks before every order: fresh data, spread, volatility, position size, daily loss and more. One failure stops the trade.
- Watches its own positions every 7 seconds, with a hard stop, break-even, trailing stop, take-profit and time limit.
- Leaves everything else in the wallet alone.
- Writes down every decision, also the refused ones.

## Run it

| You need | For |
|---|---|
| Node.js 22 | everything |
| [OKX Agent Trade Kit](https://github.com/okx/agent-trade-kit) (`okx-trade-mcp`) with a demo profile | market data and orders; your keys stay in its own configuration |
| OpenAI API key | the critic; without it no new position is opened |

```bash
git clone https://github.com/cigdem-gokdas/AURA && cd AURA
npm install
cp .env.example .env        # name your demo profile, add the OpenAI key
npm test                    # 351 tests, no exchange needed
npm run agent:preflight     # reads the exchange and checks the settings
npm run agent:run           # demo profile: evaluates, sends no orders
```

Then open `http://127.0.0.1:8787`. If the dashboard cannot start, the agent does not start either.

## Stop it

From a second terminal in the same folder:

| Command | Effect |
|---|---|
| `npm run agent:disarm` | no new entries; open positions stay protected |
| `npm run agent:kill` | no new entries, and asks at once to close AURA's own positions |

Both only confirm that the request arrived, not that the exchange filled it, so check the position on the dashboard. Neither can be undone while the agent runs: to start again, stop it and run it anew.

<details>
<summary>Live mode</summary>

Real orders need all of these together: `OKX_PROFILE=live`, `LIVE_TRADING_ARMED=true`, a passed preflight, and `LIVE_ENTRY_PROTECTION_VERIFIED=true`, which you set only after `npm run agent:attached-protection-smoke` has passed on the demo profile.

Check without arming:

```bash
OKX_PROFILE=live LIVE_TRADING_ARMED=false npm run agent:preflight
```

Start:

```bash
OKX_PROFILE=live LIVE_TRADING_ARMED=true npm run agent:run
```

Editing `.env` does not change an agent that is already running. An order with an unclear result is reconciled first and never sent again blindly.

</details>

## How it works

<picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="art/flow-mobile-dark.svg">
    <source media="(max-width: 600px)" srcset="art/flow-mobile-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="art/flow-dark.svg">
    <img src="art/flow-light.svg" width="860" alt="Market data is read, up to 12 pairs are scored, a language model criticises the best one, 26 risk checks decide, only then an order is sent, and open positions are protected every seven seconds. Every decision is recorded; the dashboard and the status server only read.">
</picture>

The reading and the writing connection to the exchange are two separate processes. The reading one is locked to read-only by the server; the writing one is given to the order engine and to nothing else.

## Settings

The most important ones; [`.env.example`](.env.example) has them all.

| Name | What it does | Default |
|---|---|---|
| `UNIVERSE_SIZE` | pairs watched per day | 12 |
| `MAX_CONCURRENT_POSITIONS` | open positions at once | 3 |
| `RISK_PER_TRADE_PCT` | share of equity at risk per trade | 0.005 (0.5 %) |
| `MAX_TOTAL_EXPOSURE_PCT` | share of equity in the market | 0.25 (25 %) |
| `HARD_DAILY_LOSS_PCT` | no new entries after this daily loss | 0.03 (3 %) |
| `OPPORTUNITY_SCORE_THRESHOLD` | lowest score that may be proposed | 65 |
| `MAX_SPREAD_BPS` | widest spread; must be set, or every entry is refused | empty |
| `LLM_MAX_DAILY_COST_USD` | daily limit for the language model | 2.00 |
| `AURA_DASHBOARD_PORT` | local port of the dashboard | 8787 |
| `AURA_CONTROL_SOCKET_PATH` | where `disarm` and `kill` reach the agent | `.aura/agent-control.sock` |

## Tech stack

| Part | Technology | What it does here |
|---|---|---|
| Agent | TypeScript, Node.js | the slow loop decides, the fast loop protects |
| Exchange | OKX Agent Trade Kit over MCP | market data, account, spot orders |
| Critic | OpenAI, Zod | one structured opinion: agree, disagree or abstain |
| Dashboard | React, Vite, WebSocket | read-only view of every decision |
| Status server | MCP | lets Claude and others ask why nothing was traded |
| Quality | Vitest, TypeScript strict mode | tests of risk, orders, recovery and the dashboard |

## Folders

| Path | Inside |
|---|---|
| `src/signal`, `src/features`, `src/regime` | [scoring](src/signal/README.md) |
| `src/risk`, `src/monitor` | the checks and the protection |
| `src/okx`, `src/execution` | [the exchange](src/okx/README.md) and orders |
| `src/llm` | the critic and its budget |
| `src/status-mcp` | [the status server](src/status-mcp/README.md) |
| `web` | the dashboard |

## Limits

- Spot only, long only, one exchange.
- The score describes the present market. It is not a forecast.
- `scripts/backtest.ts` replays candles only; past order books and model answers are not available.
- Protection depends on a working connection to the exchange.

## License

None yet, so all rights are reserved.
