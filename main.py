from fastapi import FastAPI
from app.schemas import PrescriptionRequest, PrescriptionAnalysis, PrescriptionItem, InteractionWarning
from app.nlp_inference import extract_medications
from app.utils import check_interactions, normalize_drug_name
from app.llm_client import call_granite, call_hf_inference
from typing import List
 
app = FastAPI(title="AI Prescription Verifier")


@app.post('/analyze', response_model=PrescriptionAnalysis)
async def analyze_prescription(req: PrescriptionRequest):
    """
    Analyze a prescription:
    - Extract structured drug data using NLP.
    - Detect interactions.
    - Recommend dosages and safer alternatives via LLM.
    """

    # 1) Extract structured items from raw text if provided
    extracted_items = []
    for itm in req.raw_items:
        if itm.raw_text and not itm.name:
            ents=
             extract_medications(itm.raw_text)
            if ents:
                for e in ents:
                    extracted_items.append(
                        PrescriptionItem(
                            name=e.get("name"),
                            dosage=e.get("dosage"),
                            frequency=e.get("frequency"),
                            raw_text=itm.raw_text,
                        )
                    )
            else:
                extracted_items.append(itm)
        else:
            extracted_items.append(itm)

    # 2) Normalize drug names
    drug_names = [normalize_drug_name(i.name or (i.raw_text or "")) for i in extracted_items if i]

    # 3) Check rule-based interactions
    interactions_raw = check_interactions(drug_names)
    interactions = [
        InteractionWarning(
            drugs=rec["pair"],
            severity=rec["severity"],
            message=rec["message"],
        )
        for rec in interactions_raw
    ]

    # 4) Build prompt for LLM dosage & alternative suggestions
    drugs_for_prompt = ", ".join([n for n in drug_names if n])
    prompt = (
        f"Patient age: {req.patient.age}. "
        f"Drugs: {drugs_for_prompt}. "
        f"Provide (1) age-appropriate dos"
