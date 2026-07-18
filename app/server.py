from __future__ import annotations
from typing import Any, Dict

# IMPORTANT:
# FastMCP package names can vary slightly by environment.
# If your installation uses a different import, adjust only this line.
from fastmcp import FastMCP  # type: ignore

from .models import UserProfile, SignatureSubmission
from .engine import recommend_contracts, build_carousel_ui, validate_profile
from .workflow import generate_contract_draft, request_missing_fields, submit_signature_for_approval, approve_and_persist_contract
from .db import init_db

mcp = FastMCP(name="insurance-recommendation-mcp")


def _parse_profile(payload: Dict[str, Any]) -> UserProfile:
    return UserProfile(**payload)


@mcp.tool()
def recommend_contracts_tool(profile: Dict[str, Any]) -> Dict[str, Any]:
    """Return insurance recommendations as a horizontally scrollable carousel payload."""
    user = _parse_profile(profile)
    recs = recommend_contracts(user)
    ui = build_carousel_ui(recs)
    return ui.model_dump()


@mcp.tool()
def validate_profile_tool(profile: Dict[str, Any], selected_contract: str | None = None) -> Dict[str, Any]:
    """Validate missing fields and business rules (such as min age 18)."""
    user = _parse_profile(profile)
    return validate_profile(user, selected_contract).model_dump()


@mcp.tool()
def generate_contract_draft_tool(selected_contract: str, profile: Dict[str, Any]) -> Dict[str, Any]:
    """Create structured contract JSON. Do not invent missing values; ask the user to fill them."""
    user = _parse_profile(profile)
    draft = generate_contract_draft(selected_contract, user)
    return draft.model_dump()


@mcp.tool()
def request_missing_fields_tool(profile: Dict[str, Any], selected_contract: str) -> Dict[str, Any]:
    """Return user-friendly missing-field prompts and validation messages."""
    user = _parse_profile(profile)
    validation = validate_profile(user, selected_contract)
    return request_missing_fields(validation)


@mcp.tool()
def submit_signature_for_approval_tool(draft: Dict[str, Any], signer_name: str, user_approved: bool) -> Dict[str, Any]:
    """Capture e-signature intent and move draft into the human-approval stage."""
    from .models import ContractDraft
    draft_model = ContractDraft(**draft)
    submission = SignatureSubmission(draft_id="draft-local", signer_name=signer_name, user_approved=user_approved)
    updated = submit_signature_for_approval(draft_model, submission)
    return updated.model_dump()


@mcp.tool()
def approve_and_persist_contract_tool(draft: Dict[str, Any], human_approved: bool) -> Dict[str, Any]:
    """Back-office approval step. Persist approved JSON contract to DB."""
    from .models import ContractDraft
    draft_model = ContractDraft(**draft)
    result = approve_and_persist_contract(draft_model, human_approved)
    return result.model_dump()


def main() -> None:
    init_db()
    mcp.run()


if __name__ == "__main__":
    main()
