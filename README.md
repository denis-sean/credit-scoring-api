# Credit Scoring API

🔗 **Live API:** https://credit-scoring-api-e1rc.onrender.com/docs

A REST API that scores borrower creditworthiness on demand — built with FastAPI. Wraps a rule-based credit risk model as a callable service, complete with auto-generated interactive documentation.

## What It Does

- **`POST /score`** — score a single borrower: returns key financial ratios, a 1-100 credit score, a risk tier (Excellent / Good / Acceptable / Marginal / Poor), and a recommended lending interest rate
- **`POST /score/batch`** — score multiple borrowers in one request, automatically ranked best-first
- **`GET /docs`** — interactive Swagger UI where you can test every endpoint directly in your browser, no extra tools required

## Why an API (Not Just a Script)

A script has to be run manually and only works for one person at a time. An API is how real systems talk to each other — a loan origination platform, an internal credit dashboard, or a mobile banking app could all call this endpoint to get a live credit decision. This project demonstrates the shift from "financial analysis" to "financial software."

## Scoring Logic

The model weighs five financial ratios calculated from borrower-submitted financials:

| Ratio | What It Measures |
|---|---|
| Profit Margin | Profitability |
| Current Ratio | Short-term liquidity |
| Debt-to-Equity | Leverage |
| Asset Turnover | Efficiency |
| Interest Coverage | Ability to service debt |

Each ratio contributes to a weighted score (1-100), which maps to a risk tier and a recommended interest rate (base rate + risk premium).

## Run It Locally

```bash
pip install fastapi uvicorn pydantic

uvicorn credit_scoring_api:app --reload
```

Then open **http://127.0.0.1:8000/docs** in your browser for the full interactive interface.

## Example Request

```bash
curl -X POST http://127.0.0.1:8000/score \
  -H "Content-Type: application/json" \
  -d '{
    "borrower_name": "TechCorp Inc",
    "revenue": 5000000,
    "net_income": 750000,
    "ebit": 1250000,
    "interest_expense": 100000,
    "current_assets": 2000000,
    "current_liabilities": 800000,
    "total_assets": 8000000,
    "total_equity": 3500000,
    "total_debt": 1200000
  }'
```

**Response:**
```json
{
  "borrower_name": "TechCorp Inc",
  "profit_margin": 15.0,
  "current_ratio": 2.5,
  "debt_to_equity": 0.34,
  "asset_turnover": 0.62,
  "interest_coverage": 12.5,
  "credit_score": 100,
  "risk_tier": "Excellent",
  "recommended_rate": "5.00%"
}
```

## Tech Stack

- **FastAPI** — API framework with automatic validation and interactive docs
- **Pydantic** — request/response data validation
- **Uvicorn** — ASGI server

## Related Projects

This API exposes the same scoring logic as the standalone Credit Risk Scoring Model in [portfolio-performance-tools](https://github.com/denis-sean/portfolio-performance-tools), packaged as a callable service instead of a script.

## Author

Denis Odhiambo — Finance professional building Python tools for credit risk, investment analysis, and financial automation.

**Links:** [GitHub](https://github.com/denis-sean) | [LinkedIn](https://linkedin.com/in/denis6285) | [Email](mailto:denisodhiambo.6285@gmail.com)
