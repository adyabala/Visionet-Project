from fastapi import APIRouter

from orchestrator.orchestrator import Orchestrator

from schemas.predict_request import PredictRequest
from schemas.predict_response import PredictResponse

router = APIRouter()


@router.post("/company", response_model=PredictResponse)
def predict_company(request: PredictRequest):

    orchestrator = Orchestrator()

    context = orchestrator.run(request)

    return PredictResponse(
        company=request.company,
        forecast=context.forecast,
        health=context.health,
        risk=context.risk,
        recommendation=context.recommendation,
        summary=context.summary
    )