import json
from pathlib import Path

from models.clinical_case import ClinicalCase
from services.assessment_engine import AssessmentEngine


def load_case():
    data = json.loads(Path('cases/case001/case.json').read_text(encoding='utf-8'))
    return ClinicalCase.from_dict(data)


def full_correct_answers():
    return {
        'clinical_information': [
            'Jantung berdebar', 'Cepat lelah', 'Dada tidak nyaman',
            'Tekanan darah 160/100 mmHg', 'Nadi sesekali tidak teratur'
        ],
        'ecg_interpretation': {
            'rhythm': 'Irregular',
            'qrs': 'Wide',
            'premature_beat': 'Present',
            'p_wave_before_premature': 'Absent',
        },
        'diagnosis': 'Premature Ventricular Contraction (PVC)',
        'diagnosis_reasoning': 'Palpitasi dan denyut prematur pada ECG mendukung diagnosis ventrikel.',
        'clinical_decision': 'Rujuk',
        'decision_reasoning': 'Karena palpitasi, hipertensi, dan temuan ECG, pasien perlu rujuk.',
    }


def test_case001_loads_with_expected_contract():
    case = load_case()
    assert case.id == 'case001'
    assert case.ecg['record'] == '100'
    assert case.ecg['annotation_index'] == 1908
    assert case.assessment['domains'] == ['D1', 'D2', 'D3', 'D4', 'D5', 'D6']


def test_all_correct_answers_score_full_draft():
    result = AssessmentEngine().evaluate(load_case(), full_correct_answers())
    assert result['scored_domain_count'] == 6
    assert result['draft_percentage'] == 100.0
    assert result['final_percentage'] == 100.0
    assert result['weights_applied'] is False
    assert result['pass_fail_applied'] is False
    assert all(item['score'] == 4 for item in result['domains'])


def test_empty_answers_do_not_get_credit():
    result = AssessmentEngine().evaluate(load_case(), {})
    assert result['scored_domain_count'] == 6
    assert result['draft_percentage'] == 0.0
    assert all(item['score'] == 0 for item in result['domains'])


def test_valid_weights_are_normalized_and_applied():
    case = load_case()
    case.assessment['weights'] = {d: i for i, d in enumerate(['D1','D2','D3','D4','D5','D6'], 1)}
    result = AssessmentEngine().evaluate(case, full_correct_answers())
    assert result['weights_applied'] is True
    assert result['weighted_percentage'] == 100.0
    assert abs(sum(result['weights'].values()) - 1.0) < 1e-9


def test_invalid_weights_fall_back_to_draft_score():
    case = load_case()
    case.assessment['weights'] = {'D1': 1, 'D2': 1}
    result = AssessmentEngine().evaluate(case, full_correct_answers())
    assert result['weights_applied'] is False
    assert result['weighted_percentage'] is None
    assert result['final_percentage'] == result['draft_percentage']
