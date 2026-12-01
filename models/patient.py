"""
============================================================
Heart Detective
------------------------------------------------------------
File    : patient.py
Author  : Heart Detective Team
Version : 1.0.0

Description
-----------
Domain model representing one patient.

A Patient owns multiple clinical visits and stores
personal information used throughout the game.
============================================================
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from .visit import Visit


@dataclass(slots=True)
class Patient:
    """
    Represents one patient in Heart Detective.
    """

    # ======================================================
    # Identity
    # ======================================================

    id: str

    name: str

    age: int

    gender: str

    occupation: str

    avatar: str

    # ======================================================
    # Background
    # ======================================================

    description: str

    personality: str

    history: list[str] = field(default_factory=list)

    # ======================================================
    # Clinical Timeline
    # ======================================================

    visits: list[Visit] = field(default_factory=list)

    # ======================================================
    # Progress
    # ======================================================

    current_visit: int = 0

    unlocked: bool = False

    # ======================================================
    # Helper Properties
    # ======================================================

    @property
    def active_visit(self) -> Visit:
        """
        Returns the currently active visit.
        """

        return self.visits[self.current_visit]

    @property
    def total_visits(self) -> int:
        """
        Returns the total number of visits.
        """

        return len(self.visits)

    @property
    def completed_visits(self) -> int:
        """
        Returns the number of completed visits.
        """

        return sum(
            visit.completed
            for visit in self.visits
        )

    @property
    def progress(self) -> float:
        """
        Returns overall patient progress
        as a value between 0.0 and 1.0.
        """

        if self.total_visits == 0:
            return 0.0

        return self.completed_visits / self.total_visits

    @property
    def is_completed(self) -> bool:
        """
        Returns True if all visits are completed.
        """

        return (
            self.completed_visits ==
            self.total_visits
        )

    @property
    def display_name(self) -> str:
        """
        Returns a formatted patient name.
        """

        return f"{self.name} ({self.age} Tahun)"

    @property
    def age_group(self) -> str:
        """
        Returns the patient's age group.
        """

        if self.age >= 65:
            return "Lansia"

        if self.age >= 18:
            return "Dewasa"

        return "Remaja"

    @property
    def avatar_path(self) -> Path:
        """
        Returns the full avatar path.
        """

        return Path("assets") / "patients" / self.avatar

        # ======================================================
    # Factory
    # ======================================================

    @classmethod
    def from_dict(
        cls,
        data: dict[str, Any],
    ) -> "Patient":
        """
        Create a Patient instance from a dictionary.
        """

        visits = [

            Visit.from_dict(visit)

            for visit in data.get(
                "visits",
                [],
            )

        ]

        return cls(

            id=data["id"],

            name=data["name"],

            age=data["age"],

            gender=data["gender"],

            occupation=data["occupation"],

            avatar=data["avatar"],

            description=data["description"],

            personality=data["personality"],

            history=data.get(
                "history",
                [],
            ),

            visits=visits,

            current_visit=data.get(
                "current_visit",
                0,
            ),

            unlocked=data.get(
                "unlocked",
                False,
            ),
        )