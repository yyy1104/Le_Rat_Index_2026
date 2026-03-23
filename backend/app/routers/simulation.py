from fastapi import APIRouter, HTTPException
from app.models.api_models import SimulateRequest, SimulateResponse
from app.services.simulation_service import simulate

router = APIRouter()


@router.post("/simulate", response_model=SimulateResponse)
async def run_simulation(req: SimulateRequest):
    try:
        return simulate(req.candidate_id, req.arrondissement_id, req.lifestyle_id)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
