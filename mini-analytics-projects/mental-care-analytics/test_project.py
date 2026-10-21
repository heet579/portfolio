from generate_data import generate, validate
from access_control import permitted_view


def test_generated_data_is_valid():
    tables = generate()
    validate(tables)
    assert len(tables["patients"]) == 1200
    assert len(tables["referrals"]) == 2100


def test_generation_is_deterministic():
    first, second = generate(), generate()
    assert first["sessions"].equals(second["sessions"])


def test_analyst_view_excludes_patient_identifiers():
    tables = generate()
    view = permitted_view("Service analyst", tables["patients"], tables["referrals"], tables["sessions"])
    assert "patient_id" not in view.columns
    assert "wellbeing_score" not in view.columns


def test_clinician_view_is_row_scoped():
    tables = generate()
    view = permitted_view("Clinician", tables["patients"], tables["referrals"], tables["sessions"], "CLN-001")
    assert set(view.clinician_id) == {"CLN-001"}
