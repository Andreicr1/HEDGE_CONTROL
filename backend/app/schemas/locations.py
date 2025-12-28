from datetime import datetime

from pydantic import BaseModel


class WarehouseLocationCreate(BaseModel):
    name: str
    active: bool = True


class WarehouseLocationRead(BaseModel):
    id: int
    name: str
    active: bool
    created_at: datetime

    class Config:
        orm_mode = True
