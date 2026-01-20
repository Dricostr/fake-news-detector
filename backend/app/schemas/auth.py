from pydantic import BaseModel
from ..models.user import UserRole

class Token(BaseModel):
    access_token: str
    token_type: str
    role: UserRole
    username: str

class TokenData(BaseModel):
    email: str | None = None
    role: UserRole | None = None

class LoginRequest(BaseModel):
    email: str
    password: str