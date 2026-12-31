from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Literal

class JobSearch(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    url:str = Field(min_length=1)
    role: list[str] = Field(min_length=1)
    experience: list[str] = Field(min_length=1)
    location: list[str] = Field(min_length=1)
    posted: Literal["d", "w", "m"]

    @field_validator("role", "experience", "location", mode="before")
    @classmethod
    def clean_list(cls, value):
        if not isinstance(value, list):
            return value

        cleaned = []
        for item in value:
            if isinstance(item, str):
                stripped = item.strip()
                if stripped:
                    cleaned.append(stripped)

            else:
                cleaned.append(item)

        return cleaned


    @field_validator("posted", mode="before")
    @classmethod
    def clean_posted(cls, value):
        if isinstance(value, str):
            return value.strip().lower()       
        return value