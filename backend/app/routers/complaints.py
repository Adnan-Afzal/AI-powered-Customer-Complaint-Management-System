import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app import models, schemas
from app.agents.graph import run_complaint_pipeline
from app.database import get_db
from app.reference_data import NPM_OPTIONS, SITE_BLOCKS

router = APIRouter(prefix="/api/complaints", tags=["complaints"])


@router.get("/site-blocks")
def get_site_blocks():
    """Reference data for the 'Originating Site Block' dropdown."""
    return {"site_blocks": SITE_BLOCKS, "npm_options": NPM_OPTIONS}


@router.post("/extract", response_model=schemas.ExtractedFields)
def extract_complaint(payload: schemas.ComplaintExtractRequest):
    """Runs the LangGraph pipeline over raw complaint text (pasted from an
    email, or the text layer of an uploaded PDF/image) and returns the
    structured fields used to populate the form. Nothing is persisted here -
    the QA user reviews/edits the draft before it is submitted."""

    if not payload.raw_text or not payload.raw_text.strip():
        raise HTTPException(status_code=400, detail="raw_text must not be empty")

    result = run_complaint_pipeline(payload.raw_text)

    return schemas.ExtractedFields(
        product_name=result.get("product_name"),
        batch_lot_number=result.get("batch_lot_number"),
        manufacturing_date=result.get("manufacturing_date"),
        expiry_date=result.get("expiry_date"),
        complainant_name=result.get("complainant_name"),
        originating_site_block=result.get("originating_site_block"),
        impacted_npm=result.get("impacted_npm"),
        defect_summary=result.get("defect_summary"),
        risk_level=result.get("risk_level"),
        risk_rationale=result.get("risk_rationale"),
        warnings=result.get("warnings", []),
    )


@router.post("", response_model=schemas.ComplaintOut, status_code=201)
def create_complaint(payload: schemas.ComplaintCreate, db: Session = Depends(get_db)):
    """Persists a complaint once the QA user has reviewed (and optionally
    edited) the AI-drafted fields. Status always starts at 'Pending Triage' -
    the AI assists intake, a human makes the official disposition."""

    complaint = models.Complaint(
        raw_text=payload.raw_text,
        product_name=payload.product_name,
        batch_lot_number=payload.batch_lot_number,
        manufacturing_date=payload.manufacturing_date,
        expiry_date=payload.expiry_date,
        complainant_name=payload.complainant_name,
        originating_site_block=payload.originating_site_block,
        impacted_npm=payload.impacted_npm,
        defect_summary=payload.defect_summary,
        risk_level=payload.risk_level or models.RiskLevel.UNASSESSED.value,
        risk_rationale=payload.risk_rationale,
        status=models.ComplaintStatus.PENDING_TRIAGE.value,
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint


@router.get("", response_model=list[schemas.ComplaintOut])
def list_complaints(db: Session = Depends(get_db)):
    return db.query(models.Complaint).order_by(desc(models.Complaint.created_at)).all()


@router.get("/{complaint_id}", response_model=schemas.ComplaintOut)
def get_complaint(complaint_id: uuid.UUID, db: Session = Depends(get_db)):
    complaint = db.query(models.Complaint).filter(models.Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint
