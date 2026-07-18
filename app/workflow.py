from __future__ import annotations
from typing import Dict, Any
from .models import UserProfile, ContractDraft, SignatureSubmission, ApprovalResult
from .engine import validate_profile
from .db import persist_signed_contract


def request_missing_fields(validation) -> Dict[str, Any]:
    return {
        "kind": "notice",
        "title": "We need a few more details",
        "description": "Please fill the missing information so we can complete the contract.",
        "missing_fields": validation.missing_fields,
        "errors": validation.errors,
        "warnings": validation.warnings,
    }


def generate_contract_draft(selected_contract: str, profile: UserProfile) -> ContractDraft:
    validation = validate_profile(profile, selected_contract)
    status = "DRAFT" if validation.is_valid else "PENDING_CUSTOMER_INPUT"
    notices = []
    if validation.errors:
        notices.extend(validation.errors)
    if validation.warnings:
        notices.extend(validation.warnings)

    policy = {
        "contract_type": selected_contract,
        "coverage_summary": "Coverage generated from selected template and provided profile.",
        "country": profile.country,
    }
    pricing = {
        "premium_estimate": "TO_BE_CONFIRMED",
        "currency": "USD",
        "fees": [],
        "deductible": "TO_BE_CONFIRMED",
    }
    applicant = {k: v for k, v in profile.model_dump().items() if v not in (None, '', [], {})}

    return ContractDraft(
        contract_type=selected_contract,
        status=status,
        applicant=applicant,
        policy=policy,
        pricing=pricing,
        missing_fields=validation.missing_fields,
        notices=notices,
    )


def submit_signature_for_approval(draft: ContractDraft, submission: SignatureSubmission) -> ContractDraft:
    if not submission.user_approved:
        draft.status = "PENDING_SIGNATURE"
        draft.notices.append("User has not confirmed approval yet.")
        return draft
    draft.status = "PENDING_HUMAN_APPROVAL"
    draft.notices.append("Electronic signature captured. Awaiting human approval.")
    return draft


def approve_and_persist_contract(draft: ContractDraft, human_approved: bool) -> ApprovalResult:
    if not human_approved:
        draft.status = "REJECTED"
        draft.notices.append("Human reviewer rejected the contract.")
        return ApprovalResult(approved=False, message="Human approval rejected the contract.")
    draft.status = "APPROVED"
    return persist_signed_contract(draft)
