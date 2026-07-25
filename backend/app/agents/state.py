"""
Shared state object that flows through every node of the LangGraph pipeline.

Each node reads what it needs from the state and returns a partial dict of
updates. LangGraph merges those updates into the running state, so nodes
stay independent and easy to test/replace individually.
"""

from typing import List, Optional, TypedDict


class ComplaintAgentState(TypedDict, total=False):
    # --- Input ---
    raw_text: str

    # --- Populated by extract_fields node ---
    product_name: Optional[str]
    batch_lot_number: Optional[str]
    manufacturing_date: Optional[str]
    expiry_date: Optional[str]
    complainant_name: Optional[str]

    # --- Populated by classify_site_block node ---
    originating_site_block: Optional[str]
    impacted_npm: Optional[str]

    # --- Populated by synthesize_defect_summary node ---
    defect_summary: Optional[str]

    # --- Populated by assess_risk node ---
    risk_level: Optional[str]
    risk_rationale: Optional[str]

    # Non-fatal issues collected along the way (e.g. JSON parse fallbacks),
    # surfaced to the frontend so a QA reviewer knows what to double check.
    warnings: List[str]
