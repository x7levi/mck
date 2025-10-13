from fastapi import APIRouter

router = APIRouter(prefix="/stub", tags=["stub"])

@router.get("")
def read_stub():
    return {"message": "stub"}
