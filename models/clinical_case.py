from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass(slots=True)
class ClinicalCase:
    """Domain model for one Heart Detective clinical case."""

    id: str
    version: str
    story: Dict[str, Any]
    dialogue: Dict[str, Any]
    clinical: Dict[str, Any]
    investigations: Dict[str, Any]
    ecg: Dict[str, Any]
    assessment: Dict[str, Any]
    feedback: Dict[str, Any]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ClinicalCase":
        case_id = data.get("id", data.get("case_id", ""))
        if not case_id:
            raise ValueError("Clinical case tidak memiliki 'id' atau 'case_id'.")

        return cls(
            id=str(case_id),
            version=str(data.get("version", "1.0")),
            story=data.get("story", {}),
            dialogue=data.get("dialogue", {}),
            clinical=data.get("clinical", {}),
            investigations=data.get("investigations", {}),
            ecg=data.get("ecg", {}),
            assessment=data.get("assessment", {}),
            feedback=data.get("feedback", {}),
        )
