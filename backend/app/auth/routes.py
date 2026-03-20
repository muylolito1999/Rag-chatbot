from fastapi import APIRouter, HTTPException, Request, status
from passlib.hash import bcrypt

from app.auth.jwt_handler import create_token
from app.models.schemas import LoginRequest, LoginResponse, RegisterRequest

router = APIRouter()


@router.post("/register", response_model=LoginResponse)
async def register(request: Request, body: RegisterRequest):
    db = request.app.state.db
    existing = await db.users.find_one({"email": body.email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    hashed = bcrypt.hash(body.password)
    result = await db.users.insert_one(
        {"email": body.email, "password": hashed, "name": body.name}
    )

    token = create_token(str(result.inserted_id), body.email)
    return LoginResponse(access_token=token)


@router.post("/login", response_model=LoginResponse)
async def login(request: Request, body: LoginRequest):
    db = request.app.state.db
    user = await db.users.find_one({"email": body.email})
    if not user or not bcrypt.verify(body.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_token(str(user["_id"]), user["email"])
    return LoginResponse(access_token=token)
