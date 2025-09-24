from typing import Literal

from pydantic import BaseModel


class ExceptionDetails(BaseModel):
    problem: Literal["unique_failed", "other"]
    location: str


class ExceptionModel(BaseModel):
    status_code: int
    details: ExceptionDetails


class TokenModel(BaseModel):
    access_token: str
    refresh_token: str