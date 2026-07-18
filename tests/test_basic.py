from app.models import UserProfile
from app.engine import validate_profile, recommend_contracts
from app.workflow import generate_contract_draft


def test_age_validation():
    profile = UserProfile(full_name="Sara", age=16, country="TN")
    result = validate_profile(profile, "health_basic")
    assert result.is_valid is False
    assert any("18" in e for e in result.errors)


def test_recommend_auto_for_vehicle_owner():
    profile = UserProfile(full_name="Ali", age=30, country="TN", vehicle_owner=True)
    recs = recommend_contracts(profile)
    assert recs[0].contract_type == "auto_standard"


def test_draft_keeps_missing_fields_without_inventing_data():
    profile = UserProfile(age=30, country="TN")
    draft = generate_contract_draft("health_basic", profile)
    assert draft.status == "PENDING_CUSTOMER_INPUT"
    assert "full_name" in draft.missing_fields
