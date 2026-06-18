from pydantic import BaseModel, EmailStr, field_validator, model_validator


class ProfileUpdate(BaseModel):
    display_name: str
    email: EmailStr

    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, v: str) -> str:
        if len(v) < 1 or len(v) > 100:
            raise ValueError("Display name must be between 1 and 100 characters")
        return v


class PasswordChange(BaseModel):
    current_password: str
    new_password: str
    confirm_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("New password must be at least 6 characters")
        return v

    @model_validator(mode="after")
    def check_passwords_match(self) -> "PasswordChange":
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self
