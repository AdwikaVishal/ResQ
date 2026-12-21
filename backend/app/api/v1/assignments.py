from fastapi import APIRouter

router = APIRouter()


@router.post("/{incident_id}/assign")
def assign_incident(incident_id: str):
    return {"status": "placeholder"}


@router.get("/")
def list_assignments():
    return {"status": "placeholder"}