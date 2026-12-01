"""
Heart Detective - AHP Service
Version: 1.0.0

Purpose:
- Menyimpan 15 pairwise comparison untuk D1-D6
- Membentuk matriks AHP
- Menghitung bobot prioritas
- Menghitung lambda max
- Menghitung CI dan CR
- Mendukung agregasi beberapa expert menggunakan geometric mean

Catatan:
AHP digunakan untuk menentukan bobot relatif D1-D6,
bukan untuk menentukan skor kemampuan learner.
"""

from __future__ import annotations

from math import prod
from typing import Dict, List, Optional, Tuple


# ============================================================
# DOMAIN
# ============================================================

DOMAIN_KEYS = (
    "D1",
    "D2",
    "D3",
    "D4",
    "D5",
    "D6",
)

DOMAIN_NAMES = {
    "D1": "Clinical Information",
    "D2": "Diagnostic Test Interpretation",
    "D3": "Diagnosis",
    "D4": "Diagnostic Reasoning",
    "D5": "Clinical Decision",
    "D6": "Decision Reasoning",
}


# ============================================================
# AHP SCALE
# ============================================================

SAATY_SCALE = {
    1: "Sama penting",
    2: "Sedikit lebih penting",
    3: "Cukup lebih penting",
    4: "Antara 3 dan 5",
    5: "Lebih penting",
    6: "Antara 5 dan 7",
    7: "Sangat lebih penting",
    8: "Antara 7 dan 9",
    9: "Mutlak lebih penting",
}


# Random Index untuk ukuran matriks AHP.
# Kita hanya menggunakan n = 6 untuk D1-D6.
RI_TABLE = {
    1: 0.00,
    2: 0.00,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}


# ============================================================
# PAIRWISE PAIRS
# ============================================================

def get_pairwise_pairs() -> List[Tuple[str, str]]:
    """
    Menghasilkan seluruh pasangan unik D1-D6.

    Untuk 6 domain:
    C(6, 2) = 15 pasangan.
    """

    pairs = []

    for i in range(len(DOMAIN_KEYS)):
        for j in range(i + 1, len(DOMAIN_KEYS)):
            pairs.append(
                (
                    DOMAIN_KEYS[i],
                    DOMAIN_KEYS[j],
                )
            )

    return pairs


PAIRWISE_PAIRS = get_pairwise_pairs()


# ============================================================
# EMPTY INPUT
# ============================================================

def create_empty_pairwise_input() -> Dict[str, Optional[float]]:
    """
    Membuat struktur kosong untuk 15 pairwise comparison.

    Nilai:
    - None = belum diisi
    - > 1 = domain pertama lebih penting
    - 1 = sama penting
    - < 1 = domain kedua lebih penting
    """

    return {
        pair_key(d1, d2): None
        for d1, d2 in PAIRWISE_PAIRS
    }


def pair_key(
    domain_a: str,
    domain_b: str,
) -> str:
    """
    Membuat key pairwise yang konsisten.

    Contoh:
    D1, D2 -> D1_vs_D2
    """

    return f"{domain_a}_vs_{domain_b}"


# ============================================================
# VALIDATION
# ============================================================

def validate_domain(
    domain: str,
) -> None:

    if domain not in DOMAIN_KEYS:
        raise ValueError(
            f"Domain tidak valid: {domain}"
        )


def validate_pairwise_value(
    value: float,
) -> None:
    """
    Pairwise value harus berada pada skala AHP 1-9
    atau reciprocal 1/2 ... 1/9.
    """

    if value <= 0:
        raise ValueError(
            "Nilai pairwise harus lebih besar dari 0."
        )

    valid_values = set()

    for value_int in range(1, 10):
        valid_values.add(float(value_int))
        valid_values.add(1.0 / value_int)

    # Toleransi floating point
    if not any(
        abs(value - valid) < 1e-9
        for valid in valid_values
    ):
        raise ValueError(
            "Nilai pairwise harus berasal dari skala "
            "Saaty 1-9 atau reciprocal-nya."
        )


def validate_pairwise_input(
    comparisons: Dict[str, Optional[float]],
) -> Tuple[bool, List[str]]:
    """
    Memeriksa apakah seluruh 15 comparison telah diisi.
    """

    errors = []

    for d1, d2 in PAIRWISE_PAIRS:

        key = pair_key(d1, d2)

        if key not in comparisons:

            errors.append(
                f"Comparison {d1} vs {d2} belum tersedia."
            )

            continue

        value = comparisons[key]

        if value is None:

            errors.append(
                f"Comparison {d1} vs {d2} belum diisi."
            )

            continue

        try:
            validate_pairwise_value(float(value))

        except ValueError as exc:

            errors.append(
                f"{d1} vs {d2}: {exc}"
            )

    return (
        len(errors) == 0,
        errors,
    )


# ============================================================
# MATRIX
# ============================================================

def build_pairwise_matrix(
    comparisons: Dict[str, float],
) -> List[List[float]]:
    """
    Membentuk matriks AHP 6x6.

    a[i][i] = 1

    Jika D1 vs D2 = 5:

        a[D1][D2] = 5
        a[D2][D1] = 1/5
    """

    size = len(DOMAIN_KEYS)

    matrix = [
        [0.0 for _ in range(size)]
        for _ in range(size)
    ]

    # diagonal
    for i in range(size):
        matrix[i][i] = 1.0

    # pairwise values
    for d1, d2 in PAIRWISE_PAIRS:

        key = pair_key(d1, d2)

        value = float(
            comparisons[key]
        )

        i = DOMAIN_KEYS.index(d1)
        j = DOMAIN_KEYS.index(d2)

        matrix[i][j] = value
        matrix[j][i] = 1.0 / value

    return matrix


# ============================================================
# PRIORITY WEIGHT
# ============================================================

def calculate_priority_weights(
    matrix: List[List[float]],
    max_iterations: int = 1000,
    tolerance: float = 1e-12,
) -> Tuple[List[float], float]:
    """
    Menghitung principal eigenvector dengan power iteration.

    Return:
        weights
        lambda_max
    """

    n = len(matrix)

    if n == 0:
        raise ValueError(
            "Matriks AHP tidak boleh kosong."
        )

    # Initial vector
    weights = [
        1.0 / n
        for _ in range(n)
    ]

    for _ in range(max_iterations):

        # Matrix x vector
        new_vector = []

        for i in range(n):

            value = sum(
                matrix[i][j] * weights[j]
                for j in range(n)
            )

            new_vector.append(value)

        # Normalize
        total = sum(new_vector)

        if total == 0:
            raise ValueError(
                "Matriks menghasilkan total bobot 0."
            )

        new_weights = [
            value / total
            for value in new_vector
        ]

        # convergence
        difference = max(
            abs(
                new_weights[i]
                - weights[i]
            )
            for i in range(n)
        )

        weights = new_weights

        if difference < tolerance:
            break

    # A * w
    weighted_sum = []

    for i in range(n):

        value = sum(
            matrix[i][j] * weights[j]
            for j in range(n)
        )

        weighted_sum.append(value)

    # lambda_i = (Aw)_i / w_i
    lambda_values = []

    for i in range(n):

        if weights[i] == 0:
            continue

        lambda_values.append(
            weighted_sum[i]
            / weights[i]
        )

    lambda_max = sum(
        lambda_values
    ) / len(lambda_values)

    return (
        weights,
        lambda_max,
    )


# ============================================================
# CONSISTENCY
# ============================================================

def calculate_consistency(
    lambda_max: float,
    matrix_size: int,
) -> Dict[str, float | Optional[float]]:
    """
    Menghitung:
    - CI
    - RI
    - CR

    Untuk n=6:
        CI = (lambda_max - 6) / 5
        CR = CI / 1.24
    """

    n = matrix_size

    if n <= 2:
        return {
            "lambda_max": lambda_max,
            "CI": 0.0,
            "RI": 0.0,
            "CR": 0.0,
        }

    ri = RI_TABLE.get(n)

    if ri is None:
        raise ValueError(
            f"RI untuk matriks ukuran {n} belum tersedia."
        )

    ci = (
        lambda_max - n
    ) / (
        n - 1
    )

    if ri == 0:
        cr = None
    else:
        cr = ci / ri

    return {
        "lambda_max": lambda_max,
        "CI": ci,
        "RI": ri,
        "CR": cr,
    }


def is_consistent(
    cr: Optional[float],
    threshold: float = 0.10,
) -> bool:
    """
    Mengecek konsistensi AHP.

    CR <= 0.10 dianggap memenuhi
    kriteria konsistensi konvensional.
    """

    if cr is None:
        return True

    return cr <= threshold


# ============================================================
# SINGLE EXPERT
# ============================================================

def calculate_ahp(
    comparisons: Dict[str, float],
) -> Dict:
    """
    Pipeline utama AHP untuk satu expert.

    Return:
        comparisons
        matrix
        weights
        consistency
        consistent
    """

    valid, errors = validate_pairwise_input(
        comparisons
    )

    if not valid:
        raise ValueError(
            "Input AHP belum lengkap:\n"
            + "\n".join(errors)
        )

    matrix = build_pairwise_matrix(
        comparisons
    )

    weights_list, lambda_max = (
        calculate_priority_weights(
            matrix
        )
    )

    consistency = calculate_consistency(
        lambda_max=lambda_max,
        matrix_size=len(DOMAIN_KEYS),
    )

    weights = {
        DOMAIN_KEYS[i]: weights_list[i]
        for i in range(len(DOMAIN_KEYS))
    }

    return {
        "comparisons": comparisons,
        "matrix": matrix,
        "weights": weights,
        "consistency": consistency,
        "consistent": is_consistent(
            consistency["CR"]
        ),
    }


# ============================================================
# GROUP AHP
# ============================================================

def aggregate_group_comparisons(
    expert_comparisons: List[
        Dict[str, float]
    ],
) -> Dict[str, float]:
    """
    Menggabungkan pairwise comparison beberapa expert
    menggunakan geometric mean.

    a_group =
        (a1 * a2 * ... * am)^(1/m)
    """

    if not expert_comparisons:
        raise ValueError(
            "Minimal satu expert diperlukan."
        )

    valid_count = len(
        expert_comparisons
    )

    result = {}

    for d1, d2 in PAIRWISE_PAIRS:

        key = pair_key(d1, d2)

        values = []

        for expert in expert_comparisons:

            if key not in expert:
                raise ValueError(
                    f"{key} tidak ditemukan "
                    "pada data expert."
                )

            value = float(
                expert[key]
            )

            validate_pairwise_value(
                value
            )

            values.append(value)

        # geometric mean
        geometric_mean = (
            prod(values)
            ** (
                1.0 / valid_count
            )
        )

        result[key] = geometric_mean

    return result


def calculate_group_ahp(
    expert_comparisons: List[
        Dict[str, float]
    ],
) -> Dict:
    """
    Pipeline AHP untuk beberapa expert.

    Tahapan:
        Expert comparison
        ↓
        Geometric mean
        ↓
        Group matrix
        ↓
        Priority weights
        ↓
        CI / CR
    """

    group_comparisons = (
        aggregate_group_comparisons(
            expert_comparisons
        )
    )

    result = calculate_ahp(
        group_comparisons
    )

    result["expert_count"] = len(
        expert_comparisons
    )

    result[
        "expert_comparisons"
    ] = expert_comparisons

    return result


# ============================================================
# SESSION STATE HELPERS
# ============================================================

AHP_RESULT_KEY = "ahp_result"
AHP_COMPARISONS_KEY = "ahp_comparisons"


def create_empty_ahp_result() -> Dict:
    """
    Struktur awal hasil AHP.
    """

    return {
        "comparisons": create_empty_pairwise_input(),
        "matrix": None,
        "weights": {
            domain: None
            for domain in DOMAIN_KEYS
        },
        "consistency": {
            "lambda_max": None,
            "CI": None,
            "RI": 1.24,
            "CR": None,
        },
        "consistent": None,
        "expert_count": 0,
        "expert_comparisons": [],
    }


def get_ahp_result_from_session(
    session_state,
) -> Dict:
    """
    Mengambil hasil AHP dari Streamlit session state.
    """

    result = session_state.get(
        AHP_RESULT_KEY
    )

    if result is None:
        result = create_empty_ahp_result()

        session_state[
            AHP_RESULT_KEY
        ] = result

    return result


def save_ahp_result_to_session(
    session_state,
    result: Dict,
) -> None:
    """
    Menyimpan hasil AHP ke session state.
    """

    session_state[
        AHP_RESULT_KEY
    ] = result


# ============================================================
# WEIGHT VALIDATION
# ============================================================

def validate_weights(
    weights: Dict[str, Optional[float]],
) -> bool:
    """
    Memastikan semua bobot tersedia,
    positif/tidak negatif, dan totalnya ≈ 1.
    """

    if not all(
        domain in weights
        for domain in DOMAIN_KEYS
    ):
        return False

    values = [
        weights[domain]
        for domain in DOMAIN_KEYS
    ]

    if any(
        value is None
        for value in values
    ):
        return False

    if any(
        value < 0
        for value in values
    ):
        return False

    total = sum(values)

    return abs(
        total - 1.0
    ) < 1e-6


def get_weight_percentages(
    weights: Dict[str, float],
) -> Dict[str, float]:
    """
    Mengubah bobot 0-1 menjadi persentase.
    """

    return {
        domain: weights[domain] * 100
        for domain in DOMAIN_KEYS
    }


# ============================================================
# APPLY TO ASSESSMENT
# ============================================================

def apply_ahp_weights_to_assessment(
    assessment: Dict,
    weights: Dict[str, float],
) -> Dict:
    """
    Memasukkan bobot AHP ke assessment_result.

    Tidak menghitung final score di sini.
    Perhitungan final score tetap menjadi tanggung jawab
    scoring_service.py.
    """

    if not validate_weights(
        weights
    ):
        raise ValueError(
            "Bobot AHP tidak valid."
        )

    assessment[
        "weights"
    ] = {
        domain: float(
            weights[domain]
        )
        for domain in DOMAIN_KEYS
    }

    return assessment