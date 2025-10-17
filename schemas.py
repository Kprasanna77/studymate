from pydantic import BaseModel, Field
from typing import List, Optional


class Patient(BaseModel):
age: int
weight_kg: Optional[float] = None


class PrescriptionItem(BaseModel):
raw_text: Optional[str] = None
name: Optional[str] = None
dosage: Optional[str] = None
frequency: Optional[str] = None


class PrescriptionRequest(BaseModel):
patient: Patient
items: List[PrescriptionItem]


class InteractionWarning(BaseModel):
drugs: List[str]
severity: str
message: str


class PrescriptionAnalysis(BaseModel):
extracted: List[PrescriptionItem]
interactions: List[InteractionWarning]
dosage_recommendations: List[str]
alternatives: List[str]