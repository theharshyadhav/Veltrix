from fastapi import APIRouter, HTTPException
from app.models.schemas import LoginRequest, LoginResponse
from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])

# Demo-only operator directory. Replace with a real user table + hashed passwords.
_DEMO_OPERATORS = {"commander@veltrix.ai"}


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest):
    if body.operator_id not in _DEMO_OPERATORS:
        raise HTTPException(status_code=401, detail="Unknown operator")
    token = create_access_token(subject=body.operator_id)
    return LoginResponse(access_token=token, operator_id=body.operator_id)
