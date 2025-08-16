
from dataclasses import dataclass
from typing import Dict, List, Tuple
import re
from .prompts import needs_infection_prompts, needs_spinal_infection_prompts, VTE_LINE

@dataclass
class TriageOutput:
    summary: str
    triage: str  # emoji + label
    plan: List[str]

def _extract_age_gender(text: str) -> str:
    # naive heuristic: look for patterns like "45F", "45 M", "45-year-old female"
    t = text or ""
    m = re.search(r'(\d{1,3})\s*[- ]?(?:year[- ]old|yo)?\s*(male|female|m|f)\b', t, re.I)
    if m:
        age = m.group(1)
        sex = m.group(2).strip().upper()
        sex = {"MALE":"M","FEMALE":"F","M":"M","F":"F"}.get(sex, sex)
        return f"{age}{sex}"
    m2 = re.search(r'\b(\d{1,3})\s*(M|F)\b', t, re.I)
    if m2:
        return f"{m2.group(1)}{m2.group(2).upper()}"
    return "Age/Gender: not specified"

def _triage_label(text: str) -> str:
    low = (text or "").lower()
    if "abscess" in low or "sepsis" in low or "intracranial abscess" in low:
        return "🔴 Urgent — suspected intracranial abscess"
    if "aneurysm" in low or "subarachnoid" in low:
        return "🔴 Urgent — vascular concern"
    if "pituitary" in low or "sellar" in low or "suprasellar" in low:
        return "🟠 Needs specialist input — pituitary/sellar pathway"
    if "discitis" in low or "osteomyelitis" in low:
        return "🟠 Needs specialist input — probable spinal infection"
    return "🟠 Needs specialist input"

def _missing_prompts(text: str) -> List[str]:
    prompts = [
        "Past medical history.",
        "Neurosurgically relevant medications (anticoagulants/antiplatelets, antiepileptics, steroids, chemo/radiotherapy).",
        "Functional baseline.",
        "Full neurological examination with GCS."
    ]
    if needs_spinal_infection_prompts(text):
        prompts = [
            "Full neurological exam including dermatomal/myotomal mapping.",
            "Cauda equina screen (saddle anaesthesia, urinary retention/incontinence, bowel symptoms).",
            "Post-void residual bladder scan if CES suspected and not already provided.",
            "Past medical history.",
            "Neurosurgically relevant medications (anticoagulants/antiplatelets, antiepileptics, steroids, chemo/radiotherapy).",
            "Functional baseline.",
            "CRP, WCC, temperature, ESR.",
            "Blood cultures (before antibiotics if possible).",
            "Infection source history (ENT/dental/sinus/chest/skin/UTI/IVDU/wound).",
            "Immunosuppression status (e.g., HIV, chemotherapy, transplant, steroids).",
            "Recent spinal procedures/instrumentation and wound status.",
            "Antibiotics already given (drug, dose, timing).",
        ]
    elif needs_infection_prompts(text):
        prompts.extend([
            "CRP, WCC.",
            "Febrile status (temperature).",
            "Infection source history (ENT/dental/sinus/chest/skin/wound).",
            "Blood cultures sent?",
            "Immunosuppression status (HIV/chemotherapy/transplant/steroids).",
        ])
    return prompts

def _summarise_input(text: str) -> Dict[str,str]:
    # Minimal, deterministic mapping
    return {
        "Presenting complaint + duration": "Extract from referral text (free).",
        "PMH": "Not provided.",
        "MH (neurosurgically relevant)": "Not provided.",
        "SH (functional baseline)": "Not provided.",
        "O/e": "Not provided.",
        "Imaging summary": "Extract from referral text (free).",
    }

def initial_phase(text: str) -> TriageOutput:
    age_gender = _extract_age_gender(text)
    triage = _triage_label(text)
    fields = _summarise_input(text)
    # Build summary block
    lines = [f"**{age_gender}**"]
    for k in ["Presenting complaint + duration","PMH","MH (neurosurgically relevant)","SH (functional baseline)","O/e","Imaging summary"]:
        lines.append(f"- **{k}:** {fields[k]}")
    summary = "\n".join(lines)
    plan = ["Please provide:"] + [f"- {p}" for p in _missing_prompts(text)]
    return TriageOutput(summary=summary, triage=triage, plan=plan)

def final_phase(original_text: str, updates_text: str) -> TriageOutput:
    # In a real engine, parse updates; here we produce a compliant plan template based on pathways
    age_gender = _extract_age_gender(original_text)
    triage = _triage_label(original_text)
    # Simple heuristics for pathway
    low = original_text.lower()
    plan: List[str] = []
    if "pituitary" in low or "sellar" in low or "suprasellar" in low:
        plan = [
            "MRI pituitary protocol with contrast (dynamic sequences).",
            "Baseline pituitary panel: cortisol, ACTH, TSH, free T4, prolactin (check for hook effect), LH, FSH, sex hormone as applicable, IGF-1; plus U&Es, sodium, glucose.",
            "Endocrinology review at DGH for assessment and replacement if deficient.",
            "Route to CUH Pituitary MDT (single pathway).",
        ]
    elif "abscess" in low or "ring-enhancing" in low or "fever" in low:
        plan = [
            "Admit under neurosurgery at CUH.",
            "Start empiric IV antibiotics per CUH protocol (defer regimen to microbiology).",
            "Urgent MRI brain with contrast + DWI.",
            "Pre-op bloods including PT, APTT, platelets.",
            "Discuss with CUH microbiology once cultures available.",
        ]
    elif "discitis" in low or "osteomyelitis" in low:
        plan = [
            "MRI whole spine with contrast to define extent.",
            "Blood cultures if not already taken; liaise with microbiology for targeted antibiotics.",
            "ESR/CRP trend and repeat inflammatory markers.",
            "Consider CT-guided biopsy if diagnostic uncertainty after imaging and labs.",
            "Route to Complex Spine MDT.",
        ]
    else:
        plan = ["Single most-appropriate MDT referral based on registrar review."]
    # Construct a minimal updated summary (the real engine would parse updates_text fields)
    summary = f"**{age_gender}**\n- **Presenting complaint + duration:** Updated from referral and referrer reply.\n- **PMH:** From referrer update.\n- **MH (neurosurgically relevant):** From referrer update.\n- **SH (functional baseline):** From referrer update.\n- **O/e:** From referrer update.\n- **Imaging summary:** From referral."
    plan.append(VTE_LINE)
    return TriageOutput(summary=summary, triage=triage, plan=plan)
