from fastapi import APIRouter

router = APIRouter()


@router.post("/register")
def register():
    return {"status": "placeholder"}


@router.post("/login")
def login():
    return {"status": "placeholder"}


@router.post("/logout")
def logout():
    return {"status": "placeholder"}


@router.get("/me")
def me():
    return {"status": "placeholder"}