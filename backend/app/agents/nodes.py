"""
The four LangGraph nodes that make up the complaint-processing pipeline.

Design choice: extraction/classification (cheap, pattern-matching tasks)
use the small & fast `gemma2-9b-it` model, while narrative synthesis and
risk judgement (tasks that benefit from stronger reasoning) use
`llama-3.3-70b-versatile`. This mirrors how a real triage team would work:
a junior reviewer pulls out the facts, a senior reviewer writes up the
assessment.
"""

import json
import re

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from app.agents.state import ComplaintAgentState
from app.config import get_settings
from app.reference_data import NPM_OPTIONS, RISK_LEVELS, SITE_BLOCKS

settings = get_settings()


def _extraction_llm(temperature: float = 0.0) -> ChatGroq:
    return ChatGroq(
        model=settings.GROQ_MODEL_EXTRACTION,
        api_key=settings.GROQ_API_KEY,
        temperature=temperature,
    )


def _reasoning_llm(temperature: float = 0.2) -> ChatGroq:
    return ChatGroq(
        model=settings.GROQ_MODEL_REASONING,
        api_key=settings.GROQ_API_KEY,
        temperature=temperature,
    )


def _parse_json_response(raw_content: str) -> dict:
    """LLMs sometimes wrap JSON in markdown fences or add stray commentary.
    Strip that defensively instead of trusting raw json.loads()."""
    text = raw_content.strip()
    text = re.sub(r"^```(json)?", "", text.strip(), flags=re.IGNORECASE).strip()
    text = re.sub(r"```$", "", text.strip()).strip()

    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        text = match.group(0)

    return json.loads(text)


# ---------------------------------------------------------------------------
# Node 1 - Extract structured product/batch fields from free-text complaint
# ---------------------------------------------------------------------------
def extract_fields(state: ComplaintAgentState) -> dict:
    system_prompt = """You are a pharmaceutical Quality Assurance data-entry assistant.
Extract structured fields from a raw customer complaint (an email, letter, or report).

Return ONLY a JSON object with exactly these keys (use null if a value is genuinely not mentioned):
{
  "product_name": string or null,
  "batch_lot_number": string or null,
  "manufacturing_date": string or null,
  "expiry_date": string or null,
  "complainant_name": string or null
}

Rules:
- "complainant_name" is whoever reported the complaint (a pharmacy, hospital, distributor, or patient name).
- Keep dates in the format they were written in the source text.
- Do not invent information that is not present in the text.
- Return raw JSON only, no markdown fences, no commentary."""

    llm = _extraction_llm()
    response = llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=state["raw_text"])]
    )

    warnings = list(state.get("warnings", []))
    try:
        data = _parse_json_response(response.content)
    except (json.JSONDecodeError, AttributeError):
        warnings.append("Field extraction returned an unparseable response; fields left blank for manual entry.")
        data = {}

    return {
        "product_name": data.get("product_name"),
        "batch_lot_number": data.get("batch_lot_number"),
        "manufacturing_date": data.get("manufacturing_date"),
        "expiry_date": data.get("expiry_date"),
        "complainant_name": data.get("complainant_name"),
        "warnings": warnings,
    }


# ---------------------------------------------------------------------------
# Node 2 - Classify which manufacturing site block & NPM are implicated
# ---------------------------------------------------------------------------
def classify_site_block(state: ComplaintAgentState) -> dict:
    system_prompt = f"""You are a pharmaceutical Quality Assurance triage assistant.

Given a customer complaint and the product name, decide:
1. Which manufacturing site block most likely produced this product. Choose EXACTLY one from this list:
{json.dumps(SITE_BLOCKS)}

2. Whether any Non-Product Material (NPM - packaging, labels, printed inserts) is implicated by the complaint.
   Choose EXACTLY one from this list:
{json.dumps(NPM_OPTIONS)}

Return ONLY a JSON object:
{{
  "originating_site_block": string (must be one of the list above),
  "impacted_npm": string (must be one of the list above)
}}
Raw JSON only, no markdown fences, no commentary."""

    user_prompt = f"Product name: {state.get('product_name') or 'Unknown'}\n\nComplaint text:\n{state['raw_text']}"

    llm = _extraction_llm()
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)])

    warnings = list(state.get("warnings", []))
    try:
        data = _parse_json_response(response.content)
        site_block = data.get("originating_site_block")
        npm = data.get("impacted_npm")
        if site_block not in SITE_BLOCKS:
            warnings.append("AI suggested a site block outside the known list; please confirm manually.")
            site_block = site_block or None
        if npm not in NPM_OPTIONS:
            npm = npm or NPM_OPTIONS[-1]
    except (json.JSONDecodeError, AttributeError):
        warnings.append("Site/NPM classification failed; please classify manually.")
        site_block, npm = None, None

    return {"originating_site_block": site_block, "impacted_npm": npm, "warnings": warnings}


# ---------------------------------------------------------------------------
# Node 3 - Synthesize a formal QMS-style defect description
# ---------------------------------------------------------------------------
def synthesize_defect_summary(state: ComplaintAgentState) -> dict:
    system_prompt = """You are a Quality Assurance officer drafting the official defect
description for a customer complaint record, in the formal, factual, third-person
register used in GMP documentation (suitable for a QMS complaint file).

Write 2-4 sentences that state: the product and batch involved, what defect/nonconformance
was reported, and by whom, and any other quality-relevant detail (e.g. quantity of units
affected). Do not speculate about root cause. Do not include recommendations. Plain text only,
no headers, no bullet points."""

    context = f"""Extracted details:
- Product: {state.get('product_name')}
- Batch/Lot: {state.get('batch_lot_number')}
- Reported by: {state.get('complainant_name')}

Original complaint text:
{state['raw_text']}"""

    llm = _reasoning_llm()
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=context)])

    return {"defect_summary": response.content.strip()}


# ---------------------------------------------------------------------------
# Node 4 - Assess preliminary risk level
# ---------------------------------------------------------------------------
def assess_risk(state: ComplaintAgentState) -> dict:
    system_prompt = f"""You are a Quality Assurance risk assessor performing an initial
(preliminary, non-final) severity triage of a customer complaint, following the general
logic pharmaceutical companies use under ICH Q9 quality risk management:
- Critical: direct patient safety risk (e.g. wrong product, contamination, particulate
  matter in an injectable, mix-up, major potency/identity failure).
- Major: does not immediately endanger a patient but affects product quality, stability,
  or GMP compliance (e.g. discoloration, unusual odor, packaging defect exposing product).
- Minor: cosmetic or non-product issues with negligible quality impact (e.g. carton
  dent, minor label smudge not affecting readability).

Return ONLY a JSON object:
{{
  "risk_level": one of {json.dumps(RISK_LEVELS)},
  "risk_rationale": a single sentence explaining the classification
}}
This is a PRELIMINARY AI suggestion only - a human QA reviewer makes the final disposition.
Raw JSON only, no markdown fences, no commentary."""

    llm = _reasoning_llm()
    response = llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=state.get("defect_summary") or state["raw_text"])]
    )

    warnings = list(state.get("warnings", []))
    try:
        data = _parse_json_response(response.content)
        risk_level = data.get("risk_level")
        if risk_level not in RISK_LEVELS:
            risk_level = "Major"  # conservative default
            warnings.append("Risk level could not be confidently classified; defaulted to Major for human review.")
        risk_rationale = data.get("risk_rationale")
    except (json.JSONDecodeError, AttributeError):
        warnings.append("Risk assessment failed; please assess manually.")
        risk_level, risk_rationale = "Major", "Automatic risk assessment failed; defaulted to Major pending manual review."

    return {"risk_level": risk_level, "risk_rationale": risk_rationale, "warnings": warnings}
