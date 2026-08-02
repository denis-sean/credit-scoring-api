"""
Credit Scoring API
A REST API that scores borrower creditworthiness on demand.

Run with:
    pip install fastapi uvicorn pydantic
    uvicorn credit_scoring_api:app --reload

Then visit http://127.0.0.1:8000/docs for interactive Swagger documentation,
or POST to http://127.0.0.1:8000/score with a JSON body (see example below).
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List

app = FastAPI(
    title="Credit Scoring API",
    description="Scores borrower creditworthiness (1-100) from financial metrics, "
                 "assigns a risk tier, and recommends a lending rate.",
    version="1.0.0",
)


# ============ REQUEST / RESPONSE MODELS ============

class BorrowerFinancials(BaseModel):
    borrower_name: str = Field(..., example="TechCorp Inc")
    revenue: float = Field(..., gt=0, example=5_000_000)
    net_income: float = Field(..., example=750_000)
    ebit: float = Field(..., example=1_250_000)
    interest_expense: float = Field(..., gt=0, example=100_000)
    current_assets: float = Field(..., gt=0, example=2_000_000)
    current_liabilities: float = Field(..., gt=0, example=800_000)
    total_assets: float = Field(..., gt=0, example=8_000_000)
    total_equity: float = Field(..., gt=0, example=3_500_000)
    total_debt: float = Field(..., ge=0, example=1_200_000)


class CreditScoreResponse(BaseModel):
    borrower_name: str
    profit_margin: float
    current_ratio: float
    debt_to_equity: float
    asset_turnover: float
    interest_coverage: float
    credit_score: int
    risk_tier: str
    recommended_rate: str


class BatchScoreRequest(BaseModel):
    borrowers: List[BorrowerFinancials]


# ============ SCORING LOGIC (same rules as credit_risk_scoring_model.py) ============

def calculate_ratios(b: BorrowerFinancials) -> dict:
    return {
        "profit_margin": (b.net_income / b.revenue) * 100,
        "current_ratio": b.current_assets / b.current_liabilities,
        "debt_to_equity": b.total_debt / b.total_equity,
        "asset_turnover": b.revenue / b.total_assets,
        "interest_coverage": b.ebit / b.interest_expense,
    }


def score_creditworthiness(ratios: dict) -> int:
    score = 50

    if ratios["profit_margin"] > 15:
        score += 20
    elif ratios["profit_margin"] > 10:
        score += 15
    elif ratios["profit_margin"] > 5:
        score += 10
    elif ratios["profit_margin"] < 0:
        score -= 15

    if ratios["current_ratio"] > 2.0:
        score += 20
    elif ratios["current_ratio"] > 1.5:
        score += 15
    elif ratios["current_ratio"] > 1.0:
        score += 10
    elif ratios["current_ratio"] < 0.8:
        score -= 20

    if ratios["debt_to_equity"] < 0.5:
        score += 20
    elif ratios["debt_to_equity"] < 1.0:
        score += 15
    elif ratios["debt_to_equity"] < 1.5:
        score += 10
    elif ratios["debt_to_equity"] > 2.0:
        score -= 15

    if ratios["asset_turnover"] > 1.5:
        score += 15
    elif ratios["asset_turnover"] > 1.0:
        score += 10
    elif ratios["asset_turnover"] > 0.5:
        score += 5

    if ratios["interest_coverage"] > 5:
        score += 15
    elif ratios["interest_coverage"] > 3:
        score += 10
    elif ratios["interest_coverage"] > 1:
        score += 5
    elif ratios["interest_coverage"] < 1:
        score -= 20

    return max(1, min(100, score))


def assign_risk_tier(score: int) -> str:
    if score >= 80:
        return "Excellent"
    elif score >= 70:
        return "Good"
    elif score >= 60:
        return "Acceptable"
    elif score >= 50:
        return "Marginal"
    return "Poor"


def calculate_rate(score: int) -> float:
    base_rate = 0.05
    risk_premium = (100 - score) * 0.001
    return base_rate + risk_premium


def score_borrower(b: BorrowerFinancials) -> CreditScoreResponse:
    ratios = calculate_ratios(b)
    score = score_creditworthiness(ratios)
    tier = assign_risk_tier(score)
    rate = calculate_rate(score)

    return CreditScoreResponse(
        borrower_name=b.borrower_name,
        profit_margin=round(ratios["profit_margin"], 2),
        current_ratio=round(ratios["current_ratio"], 2),
        debt_to_equity=round(ratios["debt_to_equity"], 2),
        asset_turnover=round(ratios["asset_turnover"], 2),
        interest_coverage=round(ratios["interest_coverage"], 2),
        credit_score=score,
        risk_tier=tier,
        recommended_rate=f"{rate:.2%}",
    )


# ============ ROUTES ============

@app.get("/")
def root():
    return {
        "service": "Credit Scoring API",
        "endpoints": {
            "POST /score": "Score a single borrower",
            "POST /score/batch": "Score multiple borrowers at once",
            "GET /docs": "Interactive Swagger documentation",
        },
    }


@app.post("/score", response_model=CreditScoreResponse)
def score_single(borrower: BorrowerFinancials):
    try:
        return score_borrower(borrower)
    except ZeroDivisionError:
        raise HTTPException(status_code=400, detail="Financial inputs must be non-zero where required.")


@app.post("/score/batch", response_model=List[CreditScoreResponse])
def score_batch(request: BatchScoreRequest):
    results = []
    for borrower in request.borrowers:
        try:
            results.append(score_borrower(borrower))
        except ZeroDivisionError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid financial inputs for borrower: {borrower.borrower_name}",
            )
    # Sort worst-to-best isn't required; sort best-first for convenience
    results.sort(key=lambda r: r.credit_score, reverse=True)
    return results
