from pydantic import BaseModel, ConfigDict


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    color: str
    is_system: bool


class CategoryCreateRequest(BaseModel):
    name: str
    color: str
