"""
============================================================
Heart Detective
------------------------------------------------------------
File    : case_repository.py
Author  : Heart Detective Team
Version : 1.0.0

Description
-----------
Repository responsible for loading ClinicalCase
objects from the cases directory.
============================================================
"""

from __future__ import annotations

import json
from pathlib import Path

from models.clinical_case import ClinicalCase


class CaseRepository:
    """
    Repository for loading clinical cases.
    """

    def __init__(
        self,
        cases_directory: Path,
    ) -> None:

        self.cases_directory = Path(cases_directory)

        if not self.cases_directory.exists():

            raise FileNotFoundError(
                f"Cases directory not found:\n"
                f"{self.cases_directory}"
            )

    # ======================================================
    # Public API
    # ======================================================

    def load(
        self,
        case_id: str,
    ) -> ClinicalCase:
        """
        Load a clinical case by its ID.
        """

        case_file = (
            self.cases_directory
            / case_id
            / "case.json"
        )

        if not case_file.exists():

            raise FileNotFoundError(
                f"Clinical case '{case_id}' not found."
            )

        return self._load_case(case_file)

    # ======================================================
    # Internal Helpers
    # ======================================================

    def _load_case(
        self,
        file: Path,
    ) -> ClinicalCase:
        """
        Load a ClinicalCase from a JSON file.
        """

        with open(
            file,
            "r",
            encoding="utf-8",
        ) as f:

            data = json.load(f)

        return ClinicalCase.from_dict(data)