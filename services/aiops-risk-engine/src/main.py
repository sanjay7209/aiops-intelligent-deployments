from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Literal, Optional
import time

app = FastAPI(title="AIOps Risk Engine")

class EvaluatePrRequest(BaseModel):
    repo: str
    commit: str
    changed_files: List[str]
    tests_passed: Optional[bool] = True
    coverage: Optional[float] = 0.85

class EvaluatePrResponse(BaseModel):
    risk_score: float
    decision: Literal["GO", "NO_GO", "NEEDS_REVIEW"]
    reasons: List[str]

class EvaluateCanaryRequest(BaseModel):
    service: str
    canary_error_rate: float

class EvaluateCanaryResponse(BaseModel):
    recommendation: Literal["PROMOTE", "ROLLBACK"]
    reason: str

CRITICAL_PATHS = ["core/", "auth/", "billing/"]

def compute_pr_risk(req: EvaluatePrRequest) -> EvaluatePrResponse:
    score = 0.1
    reasons = []

    if any(any(p in f for p in CRITICAL_PATHS) for f in req.changed_files):
        score += 0.3
        reasons.append("Touches critical paths")

    if not req.tests_passed:
        score += 0.4
        reasons.append("Tests failed")

    if req.coverage < 0.75:
        score += 0.15
        reasons.append("Coverage below 75%")

    score = max(0.0, min(1.0, score))

    if score < 0.35:
        decision = "GO"
        if not reasons:
            reasons.append("Low risk: no critical signals triggered")
    elif score < 0.65:
        decision = "NEEDS_REVIEW"
        reasons.append("Medium risk: human approval advised")
    else:
        decision = "NO_GO"
        reasons.append("High risk: block or require override")

    return EvaluatePrResponse(
        risk_score=round(score, 3),
        decision=decision,
        reasons=reasons,
    )

def compute_canary_decision(req: EvaluateCanaryRequest) -> EvaluateCanaryResponse:
    threshold = 0.02  # 2%
    if req.canary_error_rate >= threshold:
        return EvaluateCanaryResponse(
            recommendation="ROLLBACK",
            reason=f"canary_error_rate={req.canary_error_rate:.4f} >= {threshold:.2f} threshold",
        )
    else:
        return EvaluateCanaryResponse(
            recommendation="PROMOTE",
            reason=f"canary_error_rate={req.canary_error_rate:.4f} < {threshold:.2f} threshold",
        )

@app.post("/evaluate-pr", response_model=EvaluatePrResponse)
def evaluate_pr(req: EvaluatePrRequest):
    return compute_pr_risk(req)

@app.post("/evaluate-canary", response_model=EvaluateCanaryResponse)
def evaluate_canary(req: EvaluateCanaryRequest):
    return compute_canary_decision(req)

@app.get("/health")
def health():
    return {"status": "ok", "time": time.time()}
