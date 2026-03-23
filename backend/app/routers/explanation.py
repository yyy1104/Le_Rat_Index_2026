from fastapi import APIRouter, HTTPException
from app.models.api_models import CandidateExplanationResponse, ArrondissementExplanationResponse
from app.services.explanation_service import explain_candidate, explain_arrondissement

router = APIRouter()


@router.get("/explain/candidate/{candidate_id}", response_model=CandidateExplanationResponse)
async def get_candidate_explanation(candidate_id: str):
    try:
        return await explain_candidate(candidate_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/explain/arrondissement/{arr_id}", response_model=ArrondissementExplanationResponse)
async def get_arrondissement_explanation(arr_id: str):
    try:
        return await explain_arrondissement(arr_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
