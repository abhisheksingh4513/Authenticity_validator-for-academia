from __future__ import annotations
from pydantic import BaseModel
from typing import Optional

class UserLogin(BaseModel):
    email: str
    password: str

class UserRegister(BaseModel):
    username: str
    email: str
    password: str
    organization: str

class UserOut(BaseModel):
    id: str
    username: str
    email: str
    organization: str
    organization_id: Optional[str] = None

class AuthToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut