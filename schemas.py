from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

AllowedCategory = Literal["Булочки и сдоба", "Пироги и тарты", "Торты и пирожные", "Печенье", "Десерты без выпечки"]
AllowedDifficulty = Literal["Лёгкая", "Средняя", "Сложная"]
AllowedStatus = Literal["В планах", "Отработано", "Фирменный"]


class DessertCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=120, description="Название десерта")
    category: AllowedCategory = Field(default="Булочки и сдоба")
    prep_minutes: int = Field(..., gt=0, le=1440, description="Время приготовления в минутах")
    difficulty: AllowedDifficulty = Field(default="Средняя")
    status: AllowedStatus = Field(default="В планах")
    notes: Optional[str] = Field(default="", max_length=1000)

    @field_validator("title")
    @classmethod
    def strip_and_validate_title(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Название должно содержать минимум 2 символа")
        return cleaned


class DessertUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=120)
    category: Optional[AllowedCategory] = None
    prep_minutes: Optional[int] = Field(default=None, gt=0, le=1440)
    difficulty: Optional[AllowedDifficulty] = None
    status: Optional[AllowedStatus] = None
    notes: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("title")
    @classmethod
    def strip_title_if_present(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Название должно содержать минимум 2 символа")
        return cleaned


class DessertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: str
    prep_minutes: int
    difficulty: str
    status: str
    notes: Optional[str] = ""
    created_at: datetime
