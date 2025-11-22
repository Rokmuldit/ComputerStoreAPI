from pydantic import BaseModel
from app.store_manager.enums import RoleModel
from uuid import UUID
from typing import Optional

class StoreManagerCreate(BaseModel):
    name: str
    surname: str
    patronymic: str
    phone_number: str
    date_of_birth: str
    role: RoleModel

class StoreManagerOut(BaseModel):
    id: UUID
    name: str
    surname: str
    patronymic: str
    phone_number: str
    date_of_birth: str
    role: str

class StoreManagerUpdate(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    patronymic: Optional[str] = None
    phone_number: Optional[str] = None
    date_of_birth: Optional[str] = None
    role: Optional[RoleModel] = None