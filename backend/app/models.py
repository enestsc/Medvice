# app/models.py
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Literal, Any
from datetime import datetime, timezone
from uuid import uuid4

def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


Stage = Literal[
    "initial_assessment", "follow_up", "expert_evaluation",
    "lab_analysis", "lab_follow_up", "lab_final"
]

# ——— UI’deki “Tahlil Değerleri” ile birebir uyumlu ———
class LabValue(BaseModel):
    name: str = Field(max_length=200)
    # UI bazen "11" gibi string gönderebilir; tolerans için union
    value: float | str
    unit: Optional[str] = Field(default=None, max_length=200)
    normalRange: Optional[str] = None  # "12-15" biçimi
    status: Optional[Literal["normal", "high", "low"]] = None

# ——— Form (belirti) tarafı ———
class InitialForm(BaseModel):
    name: Optional[str] = Field(default=None, max_length=200)
    age: Optional[int] = None
    gender: Optional[str] = Field(default=None, max_length=200)
    symptoms: Optional[str] = Field(default=None, max_length=4000)
    duration: Optional[str] = Field(default=None, max_length=200)
    extra_notes: Optional[str] = Field(default=None, max_length=4000)

# ——— Oturum profili ———
class PatientData(BaseModel):
    # Temel
    name: Optional[str] = Field(default=None, max_length=200)
    age: Optional[int] = None
    gender: Optional[str] = Field(default=None, max_length=200)
    symptoms: Optional[str] = Field(default=None, max_length=4000)

    # Form ek alanlar
    duration: Optional[str] = Field(default=None, max_length=200)
    extra_notes: Optional[str] = Field(default=None, max_length=4000)

    # Sohbet/akış
    previousAnswers: Optional[List[str]] = Field(default=None, max_length=50)

    # LAB: UI’deki dizi yapısı
    labResults: Optional[List[LabValue]] = Field(default=None, max_length=100)

    # Serbest ek bilgi (string, number, bool…)
    additionalInfo: Optional[Dict[str, Any]] = None

class ChatTurn(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str
    ts: datetime = Field(default_factory=_utcnow)

class Session(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex)
    created_at: datetime = Field(default_factory=_utcnow)
    stage: Optional[Stage] = None
    patient: PatientData = Field(default_factory=PatientData)
    history: List[ChatTurn] = Field(default_factory=list)
    last_used_at: datetime = Field(default_factory=_utcnow)

class CreateSessionResp(BaseModel):
    session_id: str

class CompleteRequest(BaseModel):
    stage: Stage
    patientData: PatientData
    promptOverride: Optional[str] = None

class GenericMessageReq(BaseModel):
    message: str

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    mode: Literal["follow_up", "qa"] = "follow_up"

class SessionSnapshot(BaseModel):
    id: str
    stage: Optional[Stage]
    patient: PatientData
    history: List[ChatTurn]
    created_at: datetime
    last_used_at: datetime