from pydantic import BaseModel

class Registration(BaseModel):
    email: str
    password: str
    username: str

class Login(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    username: str
    email: str

class TokenResponse(BaseModel):
    refresh_token: str
    access_token: str
    token_type: str