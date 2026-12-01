"""
============================================================
Heart Detective
------------------------------------------------------------
File    : visit.py
Author  : Heart Detective Team
Version : 1.0.0

Description
-----------
Domain model representing one patient visit.

A Visit contains all information required for one
clinical encounter in Heart Detective.
============================================================
"""

from dataclasses import dataclass, field
from typing import Any

@dataclass(slots=True)
class Visit:
    """
    Represents one patient visit.
    """

    # ======================================================
    # Identity
    # ======================================================

    id: str
    visit_number: int

    # ======================================================
    # Clinical Information
    # ======================================================

    difficulty: str

    title: str

    history: list[str] = field(default_factory=list)

    # ======================================================
    # Learning
    # ======================================================

    learning_goals: list[str] = field(default_factory=list)

    estimated_time: int = 5

    # ======================================================
    # Resources
    # ======================================================

    case_id: str = ""

    ecg_file: str = ""

    # ======================================================
    # Progress
    # ======================================================

    unlocked: bool = False

    completed: bool = False

    score: float = 0.0

    # ======================================================
    # Helper Properties
    # ======================================================

    @property
    def is_passed(self) -> bool:
        """
        Returns True if player has passed this visit.
        """

        return self.score >= 70

    @property
    def progress(self) -> float:
        """
        Progress value (0.0 - 1.0).
        """

        return self.score / 100

    @property
    def difficulty_color(self) -> str:

        mapping = {

        "Easy":"success",

        "Medium":"warning",

        "Hard":"danger"
    }

        return mapping.get(
        self.difficulty,
        "primary"
    )

    @property
    def difficulty_icon(self):

        mapping={

        "Easy":"🟢",

        "Medium":"🟠",

        "Hard":"🔴"

    }

        return mapping[self.difficulty]

        # ======================================================
    # Factory
    # ======================================================

    @classmethod
    def from_dict(
        cls,
        data: dict[str, Any],
    ) -> "Visit":
        """
        Create a Visit instance from a dictionary.
        """

        return cls(

            id=data["id"],

            visit_number=data["visit_number"],

            difficulty=data["difficulty"],

            title=data["title"],

            history=data.get(
                "history",
                [],
            ),

            learning_goals=data.get(
                "learning_goals",
                [],
            ),

            estimated_time=data.get(
                "estimated_time",
                5,
            ),

            case_id=data.get(
                "case_id",
                "",
            ),

            ecg_file=data.get(
                "ecg_file",
                "",
            ),

            unlocked=data.get(
                "unlocked",
                False,
            ),

            completed=data.get(
                "completed",
                False,
            ),

            score=data.get(
                "score",
                0,
            ),
        )