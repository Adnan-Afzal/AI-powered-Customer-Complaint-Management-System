"""
Database models for the Customer Complaint module.

This mirrors the fields a real QMS complaint intake form captures for an
API/FDF (Active Pharmaceutical Ingredient / Finished Dose Form)
manufacturer: product & batch identification, facility/material impact,
and a structured defect description used for downstream investigation
and CAPA (Corrective and Preventive Action) linkage.
"""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class RiskLevel(str, enum.Enum):
    CRITICAL = "Critical"
    MAJOR = "Major"
    MINOR = "Minor"
    UNASSESSED = "Unassessed"


class ComplaintStatus(str, enum.Enum):
    PENDING_TRIAGE = "Pending Triage"
    UNDER_INVESTIGATION = "Under Investigation"
    ESCALATED_TO_CAPA = "Escalated to CAPA"
    CLOSED = "Closed"


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Raw source text the copilot parsed (email body, PDF text, etc.)
    raw_text = Column(Text, nullable=False)

    # --- Section 1: Product & Batch Identification ---
    product_name = Column(String(255), nullable=True)
    batch_lot_number = Column(String(100), nullable=True)
    manufacturing_date = Column(String(50), nullable=True)
    expiry_date = Column(String(50), nullable=True)
    complainant_name = Column(String(255), nullable=True)

    # --- Section 2: Facility & Material Impact ---
    originating_site_block = Column(String(255), nullable=True)
    impacted_npm = Column(String(255), nullable=True)  # Non-Product Materials

    # --- Section 3: Defect Analysis ---
    defect_summary = Column(Text, nullable=True)
    # Stored as plain strings (validated against RiskLevel / ComplaintStatus
    # above in the API layer) rather than a SQL/StrEnum type, to keep the
    # value that goes in exactly the value that comes back out.
    risk_level = Column(String(20), default=RiskLevel.UNASSESSED.value, nullable=False)
    risk_rationale = Column(Text, nullable=True)

    status = Column(String(30), default=ComplaintStatus.PENDING_TRIAGE.value, nullable=False)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
