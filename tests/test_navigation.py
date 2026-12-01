import importlib
import sys
import types


class FakeStreamlit(types.ModuleType):
    def __init__(self):
        super().__init__('streamlit')
        self.session_state = {}

    def rerun(self):
        raise RuntimeError('rerun-called')


def load_navigation(monkeypatch):
    fake = FakeStreamlit()
    monkeypatch.setitem(sys.modules, 'streamlit', fake)
    sys.modules.pop('core.navigation', None)
    return importlib.import_module('core.navigation'), fake


def test_new_case_clears_previous_gameplay_answers(monkeypatch):
    nav, st = load_navigation(monkeypatch)
    nav.initialize()
    nav.set_selected_case('case001')
    st.session_state.update({
        'diagnosis_answer': 'PVC',
        'submitted_diagnosis': 'PVC',
        'diagnosis_reasoning': 'reason',
        'clinical_decision': 'Rujuk',
        'decision_reasoning': 'reason',
        'decision_submitted': True,
        '_ecg_prediction_case001': {'label': 'PVC'},
        'clinical_information_case001': ['finding'],
        'ecg_interpretation_case001': {'rhythm': 'Irregular'},
    })

    nav.set_selected_case('case002')

    assert nav.selected_case() == 'case002'
    assert 'diagnosis_answer' not in st.session_state
    assert 'submitted_diagnosis' not in st.session_state
    assert 'diagnosis_reasoning' not in st.session_state
    assert 'clinical_decision' not in st.session_state
    assert 'decision_reasoning' not in st.session_state
    assert 'decision_submitted' not in st.session_state
    assert '_ecg_prediction_case001' not in st.session_state
    assert 'clinical_information_case001' not in st.session_state
    assert 'ecg_interpretation_case001' not in st.session_state
