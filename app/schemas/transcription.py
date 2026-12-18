
"""Esquemas de entrada y salida de la API."""

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Segment(BaseModel):
    start: float = Field(ge=0, description="Segundo inicial del segmento")
    end: float = Field(ge=0, description="Segundo final del segmento")
    text: str = Field(description="Texto reconocido en el segmento")

    @model_validator(mode="after")
    def validate_timestamps(self):
        if self.end < self.start:
            raise ValueError("El segundo final no puede ser menor al inicial.")
        return self


class TranscriptionResponse(BaseModel):
    status: Literal["success"]
    language: str
    language_probability: float = Field(ge=0, le=1)
    duration: float = Field(ge=0)
    transcription: str
    segments: list[Segment]
