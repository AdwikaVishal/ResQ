from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def list_incidents():
    return {"status": "placeholder"}


@router.get("/{incident_id}")
def get_incident(incident_id: str):
    return {"status": "placeholder"}


@router.post("/")
def create_incident():
    return {"status": "placeholder"}


@router.patch("/{incident_id}")
def update_incident(incident_id: str):
    return {"status": "placeholder"}


@router.delete("/{incident_id}")
def delete_incident(incident_id: str):
    return {"status": "placeholder"}