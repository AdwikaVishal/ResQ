from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def list_resources():
    return {"status": "placeholder"}


@router.post("/")
def create_resource():
    return {"status": "placeholder"}


@router.patch("/{resource_id}")
def update_resource(resource_id: str):
    return {"status": "placeholder"}