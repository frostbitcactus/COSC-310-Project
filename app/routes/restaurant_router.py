from fastapi import APIRouter

router = APIRouter()

@router.get("/restaurant")
def restaurant() :
    return "restaurant router test"