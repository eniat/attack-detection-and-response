from __future__ import annotations

import re

from pydantic import BaseModel, field_validator

ALLOWED_SEVERITIES = ("Low", "Medium", "High", "Critical")

ID_PATTERN = re.compile(r"^DET-\d{3}$")
TECHNIQUE_PATTERN = re.compile(r"^T\d{4}(\.\d{3})?$")

class MitreMapping(BaseModel):

    tactic: str
    technique_id: str
    technique_name: str

    @field_validator("technique_id")
    @classmethod
    def _technique_id_format(cls, value: str) -> str:
        if not TECHNIQUE_PATTERN.match(value):
            raise ValueError(
                f"technique_id '{value}' is not a valid ATT&CK id (expected e.g. T1110 or T1110.003)"
            )
        return value


class DetectionRule(BaseModel):

    id: str
    name: str
    description: str
    severity: str
    mitre: MitreMapping
    logic: dict ={}
    evidence: list[str] = []
    recommended_actions: list[str] = []
    false_positives: list[str] = []

    @field_validator("id")
    @classmethod
    def _id_format(cls, value: str) -> str:
        if not ID_PATTERN.match(value):
            raise ValueError(f"id '{value}' must look like DET-001")
        return value

    @field_validator("severity")
    @classmethod
    def _severity_allowed(cls, value: str) -> str:
        if value not in ALLOWED_SEVERITIES:
            raise ValueError(
                f"severity '{value}' must be one of {', '.join(ALLOWED_SEVERITIES)}"
            )
        return value