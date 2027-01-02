from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime

class ApiKeyResponse(BaseModel):
    id: int
    name: str | None = None
    prefix: str
    expires_at: datetime | None = None
    revoked: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ApiKeyCreateResponse(ApiKeyResponse):
    raw_key: str

class ApiKeyCreate(BaseModel):
    name: str = Field(max_length=60)
    expires_in_days: int | None = Field(default=None, gt=0)