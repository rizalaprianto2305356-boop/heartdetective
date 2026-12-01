"""
============================================================
Heart Detective
------------------------------------------------------------
File    : ecg_service.py
Author  : Heart Detective Team
Version : 1.0.0

Description
-----------
Service responsible for loading ECG signal data.

Responsibilities
----------------
- Locate ECG signal files
- Load NumPy ECG arrays
- Validate ECG data
- Return ECG signal for visualization or AI processing

This service contains no Streamlit UI code.
============================================================
"""

from __future__ import annotations

from pathlib import Path

import numpy as np


class ECGService:
    """
    Service for loading and validating ECG signals.
    """

    def __init__(
        self,
        cases_directory: Path,
    ) -> None:

        self.cases_directory = Path(
            cases_directory
        )

        if not self.cases_directory.exists():

            raise FileNotFoundError(
                "ECG cases directory not found:\n"
                f"{self.cases_directory}"
            )

    # ======================================================
    # Public API
    # ======================================================

    def load_signal(
        self,
        case_id: str,
        signal_file: str,
    ) -> np.ndarray:
        """
        Load an ECG signal from a case directory.

        Parameters
        ----------
        case_id:
            Clinical case identifier.

        signal_file:
            ECG NumPy filename stored in case.json.

        Returns
        -------
        np.ndarray
            ECG signal.
        """

        if not signal_file:

            raise ValueError(
                f"ECG signal file is empty "
                f"for case '{case_id}'."
            )

        signal_path = (
            self.cases_directory
            / case_id.lower()
            / signal_file
        )

        if not signal_path.exists():

            raise FileNotFoundError(
                "ECG signal file not found:\n"
                f"{signal_path}"
            )

        signal = np.load(
            signal_path
        )

        return self._validate_signal(
            signal,
            signal_path,
        )

    # ======================================================
    # Validation
    # ======================================================

    @staticmethod
    def _validate_signal(
        signal: np.ndarray,
        signal_path: Path,
    ) -> np.ndarray:
        """
        Validate loaded ECG signal.
        """

        if not isinstance(
            signal,
            np.ndarray,
        ):

            raise TypeError(
                "ECG signal must be a NumPy array."
            )

        if signal.size == 0:

            raise ValueError(
                "ECG signal is empty:\n"
                f"{signal_path}"
            )

        if not np.issubdtype(
            signal.dtype,
            np.number,
        ):

            raise TypeError(
                "ECG signal must contain "
                "numeric values."
            )

        return signal