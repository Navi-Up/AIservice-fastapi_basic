"""Pydantic 모델 (요청 검증 / 응답 형식)"""
from datetime import datetime

from pydantic import BaseModel, Field

PHONE_PATTERN = r"^010-\d{4}-\d{4}$"


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, examples=["홍길동"])
    phone: str = Field(..., pattern=PHONE_PATTERN, examples=["010-1234-5678"])
    password: str = Field(..., min_length=8, max_length=20, examples=["pass1234"])


class UserOut(BaseModel):
    # password 없음 → response_model로 쓰면 응답에서 자동으로 빠짐
    id: int
    name: str
    phone: str
    created_at: datetime


class PasswordUpdate(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=20)


class UserDelete(BaseModel):
    password: str


class MessageOut(BaseModel):
    message: str
