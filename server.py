from dataclasses import dataclass
from typing import List

from fastmcp import FastMCP
from prefab_ui import PrefabApp
from prefab_ui.actions import SetState
from prefab_ui.components import (
    Badge,
    Button,
    Card,
    CardContent,
    CardDescription,
    CardFooter,
    CardHeader,
    CardTitle,
    Carousel,
    Column,
    Row,
    Separator,
    Text,
    Muted,
)

mcp = FastMCP("Contract Recommendation Server")


@dataclass
class ContractRecommendation:
    id: str
    name: str
    match_score: int
    cost_estimate: str
    deductible: str
    coverage_highlights: List[str]
    exclusions: List[str]


def get_recommendations(customer_profile: str) -> list:
    return [
        ContractRecommendation(
            id="silver-care",
            name="Silver Care Contract",
            match_score=92,
            cost_estimate="$120 / month",
            deductible="$500",
            coverage_highlights=[
                "Routine care included",
                "Emergency support",
                "Specialist visits covered",
            ],
            exclusions=[
                "Cosmetic procedures",
                "Out-of-network elective services",
            ],
        ),
        ContractRecommendation(
            id="family-plus",
            name="Family Plus Contract",
            match_score=88,
            cost_estimate="$180 / month",
            deductible="$750",
            coverage_highlights=[
                "Family-wide coverage",
                "Preventive screenings",
                "Prescription discounts",
            ],
            exclusions=[
                "Experimental treatments",
                "Non-approved providers",
            ],
        ),
        ContractRecommendation(
            id="premium-shield",
            name="Premium Shield Contract",
            match_score=81,
            cost_estimate="$260 / month",
            deductible="$250",
            coverage_highlights=[
                "Low deductible",
                "Extended hospital coverage",
                "International emergency support",
            ],
            exclusions=[
                "Pre-existing condition waiting period",
                "Luxury/private-room upgrades",
            ],
        ),
    ]


@mcp.tool(app=True)
def recommend_contracts(customer_profile: str) -> PrefabApp:
    """
    Recommend contracts as an interactive Prefab carousel.
    Returns UI components, not dictionaries or raw JSON.
    """
    contracts = get_recommendations(customer_profile)

    with PrefabApp(
        state={"selected_contract": None},
        css_class="max-w-none p-0",
    ) as app:
        with Column(gap=4, css_class="p-6 w-full"):
            Text("Recommended contracts", css_class="text-2xl font-bold")
            Muted("Swipe or use arrows to browse. Select a card to store the chosen contract in UI state.")

            # Carousel gives horizontal scrolling / carousel behavior.
            # Each direct child becomes one slide.
            with Carousel(
                visible=2.2,
                gap=16,
                show_dots=True,
                align="start",
                css_class="w-full",
            ):
                for contract in contracts:
                    with Card(css_class="min-w-[340px] h-full border shadow-sm"):
                        with CardHeader():
                            with Row(align="center", css_class="justify-between"):
                                CardTitle(contract.name)
                                Badge(
                                    f"{contract.match_score}% match",
                                    variant="success" if contract.match_score >= 90 else "secondary",
                                )

                            CardDescription(
                                f"Estimated cost: {contract.cost_estimate} · Deductible: {contract.deductible}"
                            )

                        with CardContent():
                            with Column(gap=3):
                                Text("Coverage highlights", css_class="font-semibold")
                                for item in contract.coverage_highlights:
                                    Text(f"• {item}")

                                Separator()

                                Text("Exclusions", css_class="font-semibold")
                                for item in contract.exclusions:
                                    Text(f"• {item}", css_class="text-muted-foreground")

                        with CardFooter():
                            with Row(gap=2):
                                Button(
                                    "Select contract",
                                    variant="default",
                                    on_click=SetState("selected_contract", contract.id),
                                )
                                Button(
                                    "Compare",
                                    variant="outline",
                                    on_click=SetState("selected_contract", contract.id),
                                )

    return app


if __name__ == "__main__":
    mcp.run()