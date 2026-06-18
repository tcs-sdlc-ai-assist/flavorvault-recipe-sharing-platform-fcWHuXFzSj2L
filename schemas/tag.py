from pydantic import BaseModel, field_validator


class TagCreate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if len(v) < 1 or len(v) > 50:
            raise ValueError("Tag name must be between 1 and 50 characters")
        return v


class TagUpdate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if len(v) < 1 or len(v) > 50:
            raise ValueError("Tag name must be between 1 and 50 characters")
        return v
