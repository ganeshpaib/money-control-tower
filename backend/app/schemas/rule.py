from pydantic import BaseModel, ConfigDict


class RuleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    rule_name: str | None
    match_field: str
    match_value: str
    category_id: str
    priority: int
    is_active: bool


class RuleCreateRequest(BaseModel):
    rule_name: str | None = None
    match_field: str
    match_value: str
    category_id: str
    priority: int = 100


class RuleUpdateRequest(BaseModel):
    is_active: bool | None = None
    priority: int | None = None
