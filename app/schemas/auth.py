from pydantic import BaseModel, EmailStr
from typing import Literal



# SIGNUP SCHEMA

class SignupSchema(BaseModel):

    full_name: str
    email: EmailStr
    password: str

    # Only manager or staff allowed
    role: Literal["manager", "staff"]



# LOGIN SCHEMA

class LoginSchema(BaseModel):

    email: EmailStr
    password: str



# TOKEN RESPONSE SCHEMA

class TokenSchema(BaseModel):

    access_token: str
    refresh_token: str
    token_type: str