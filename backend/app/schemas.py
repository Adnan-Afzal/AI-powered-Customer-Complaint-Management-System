"""
Pydantic schemas: the contract between the frontend and the API.

Field names match the Redux state / form fields 1:1 so the frontend can
spread an API response straight into its store without any renaming.
"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ComplaintExtractRequest(BaseModel):
    """What the copilot chat sends when the user pastes/uploads a complaint."""

    raw_text: str


class ExtractedFields(BaseModel):
    """What the LangGraph pipeline returns to populate the form."""

    product_name: Optional[str] = None
    batch_lot_number: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    complainant_name: Optional[str] = None

    originating_site_block: Optional[str] = None
    impacted_npm: Optional[str] = None

    defect_summary: Optional[str] = None
    risk_level: Optional[str] = None
    risk_rationale: Optional[str] = None

    warnings: list[str] = []


class ComplaintCreate(BaseModel):
    """Payload sent when the user reviews/edits the AI draft and clicks Submit."""

    raw_text: str
    product_name: Optional[str] = None
    batch_lot_number: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    complainant_name: Optional[str] = None
    originating_site_block: Optional[str] = None
    impacted_npm: Optional[str] = None
    defect_summary: Optional[str] = None
    risk_level: Optional[str] = None
    risk_rationale: Optional[str] = None


class ComplaintOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    raw_text: str
    product_name: Optional[str] = None
    batch_lot_number: Optional[str] = None
    manufacturing_date: Optional[str] = None
    expiry_date: Optional[str] = None
    complainant_name: Optional[str] = None
    originating_site_block: Optional[str] = None
    impacted_npm: Optional[str] = None
    defect_summary: Optional[str] = None
    risk_level: str
    risk_rationale: Optional[str] = None
    status: str
    created_at: datetime
