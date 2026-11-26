from pydantic import BaseModel

class UserRegister(BaseModel):
    login: str
    email: str
    password: str


class UserLoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    token: str
