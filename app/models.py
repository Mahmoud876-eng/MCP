from __future__ import annotations
from typing import Literal, Optional, List, Dict, Any
from pydantic import BaseModel, Field

ContractType = Literal["health_basic", "health_premium", "auto_standard", "home_protect", "life_family"]

class UserProfile(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    marital_status: Optional[str] = None
    has_children: Optional[bool] = None
    income_band: Optional[str] = None
    employment_status: Optional[str] = None
    vehicle_owner: Optional[bool] = None
    home_owner: Optional[bool] = None
    chronic_conditions: Optional[List[str]] = None
    current_insurance: Optional[List[str]] = None
    country: Optional[str] = None

class ValidationResult(BaseModel):
    is_valid: bool
    missing_fields: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)

class ContractRecommendation(BaseModel):
    contract_type: ContractType
    display_name: str
    score: float
    summary: str
    monthly_cost_estimate: str
    deductible: Optional[str] = None
    coverage_highlights: List[str] = Field(default_factory=list)
    exclusions: List[str] = Field(default_factory=list)

class CarouselCard(BaseModel):
    title: str
    subtitle: str
    body: Dict[str, Any]
    actions: List[Dict[str, Any]] = Field(default_factory=list)

class UIPayload(BaseModel):
    kind: Literal["carousel", "form", "notice"]
    title: str
    description: Optional[str] = None
    cards: List[CarouselCard] = Field(default_factory=list)
    schema: Optional[Dict[str, Any]] = None

class ContractDraft(BaseModel):
    contract_type: ContractType
    status: Literal[
        "DRAFT",
        "PENDING_CUSTOMER_INPUT",
        "PENDING_SIGNATURE",
        "PENDING_HUMAN_APPROVAL",
        "APPROVED",
        "REJECTED"
    ] = "DRAFT"
    applicant: Dict[str, Any]
    policy: Dict[str, Any]
    pricing: Dict[str, Any]
    missing_fields: List[str] = Field(default_factory=list)
    notices: List[str] = Field(default_factory=list)

class SignatureSubmission(BaseModel):
    draft_id: str
    signer_name: str
    signature_method: Literal["electronic"] = "electronic"
    user_approved: bool

class ApprovalResult(BaseModel):
    approved: bool
    message: str
    contract_id: Optional[str] = None
