from __future__ import annotations
from typing import List
from .models import UserProfile, ValidationResult, ContractRecommendation, UIPayload, CarouselCard

REQUIRED_FIELDS_BY_CONTRACT = {
    "health_basic": ["full_name", "age", "country"],
    "health_premium": ["full_name", "age", "country", "income_band"],
    "auto_standard": ["full_name", "age", "country", "vehicle_owner"],
    "home_protect": ["full_name", "age", "country", "home_owner"],
    "life_family": ["full_name", "age", "country", "marital_status"],
}

CONTRACTS = [
    {
        "contract_type": "health_basic",
        "display_name": "Health Basic",
        "summary": "Affordable health coverage for essential care.",
        "monthly_cost_estimate": "$35-$60",
        "deductible": "$500",
        "coverage_highlights": ["GP visits", "Emergency care", "Basic diagnostics"],
        "exclusions": ["Dental surgery", "Cosmetic procedures"],
    },
    {
        "contract_type": "health_premium",
        "display_name": "Health Premium",
        "summary": "Broader health coverage with specialist access.",
        "monthly_cost_estimate": "$80-$140",
        "deductible": "$250",
        "coverage_highlights": ["Specialists", "Hospitalization", "Advanced diagnostics"],
        "exclusions": ["Experimental therapy"],
    },
    {
        "contract_type": "auto_standard",
        "display_name": "Auto Standard",
        "summary": "Protection for vehicle damage and liability.",
        "monthly_cost_estimate": "$45-$110",
        "deductible": "$750",
        "coverage_highlights": ["Third-party liability", "Collision", "Roadside support"],
        "exclusions": ["Commercial fleet usage"],
    },
    {
        "contract_type": "home_protect",
        "display_name": "Home Protect",
        "summary": "Coverage for home structure and belongings.",
        "monthly_cost_estimate": "$30-$90",
        "deductible": "$1,000",
        "coverage_highlights": ["Fire", "Water damage", "Theft"],
        "exclusions": ["Negligence-related damage"],
    },
    {
        "contract_type": "life_family",
        "display_name": "Life Family",
        "summary": "Family-oriented life protection and support.",
        "monthly_cost_estimate": "$25-$120",
        "deductible": None,
        "coverage_highlights": ["Death benefit", "Family rider options", "Funeral support"],
        "exclusions": ["Fraudulent applications"],
    },
]


def validate_profile(profile: UserProfile, selected_contract: str | None = None) -> ValidationResult:
    missing = []
    errors = []
    warnings = []

    if profile.age is not None and profile.age < 18:
        errors.append("Applicant must be at least 18 years old to sign a contract.")

    required = REQUIRED_FIELDS_BY_CONTRACT.get(selected_contract, ["full_name", "age", "country"])
    for field_name in required:
        if getattr(profile, field_name, None) in (None, ""):
            missing.append(field_name)

    if profile.country is None:
        warnings.append("Pricing and legal wording may vary by country.")

    return ValidationResult(
        is_valid=(len(missing) == 0 and len(errors) == 0),
        missing_fields=missing,
        errors=errors,
        warnings=warnings,
    )


def recommend_contracts(profile: UserProfile) -> List[ContractRecommendation]:
    recommendations: List[ContractRecommendation] = []
    for item in CONTRACTS:
        score = 0.2
        ctype = item["contract_type"]
        if ctype.startswith("health") and profile.chronic_conditions:
            score += 0.4
        if ctype == "auto_standard" and profile.vehicle_owner is True:
            score += 0.6
        if ctype == "home_protect" and profile.home_owner is True:
            score += 0.6
        if ctype == "life_family" and (profile.marital_status or profile.has_children):
            score += 0.5
        if ctype == "health_basic" and profile.income_band in {"low", "medium"}:
            score += 0.2
        if ctype == "health_premium" and profile.income_band in {"high", "upper_middle"}:
            score += 0.2
        recommendations.append(ContractRecommendation(score=round(min(score, 0.99), 2), **item))
    return sorted(recommendations, key=lambda x: x.score, reverse=True)


def build_carousel_ui(recommendations: List[ContractRecommendation]) -> UIPayload:
    cards = []
    for rec in recommendations:
        cards.append(CarouselCard(
            title=rec.display_name,
            subtitle=f"Match score: {int(rec.score*100)}%",
            body={
                "summary": rec.summary,
                "cost": rec.monthly_cost_estimate,
                "deductible": rec.deductible,
                "coverage_highlights": rec.coverage_highlights,
                "exclusions": rec.exclusions,
                "layout_hint": "horizontal-scroll-card"
            },
            actions=[
                {"type": "select_contract", "label": "Choose this contract", "value": rec.contract_type},
                {"type": "open_details", "label": "See details", "value": rec.contract_type},
            ]
        ))
    return UIPayload(
        kind="carousel",
        title="Recommended insurance contracts",
        description="Swipe or scroll left and right to compare coverage, cost, and exclusions.",
        cards=cards,
        schema={
            "renderer": "prefab-carousel",
            "horizontal": True,
            "snap": True,
            "showCostBadge": True,
            "showCoverageChips": True
        }
    )
