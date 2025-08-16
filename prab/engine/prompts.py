
from typing import List

SUMMARY_FIELDS = [
    "Presenting complaint + duration",
    "PMH",
    "MH (neurosurgically relevant)",
    "SH (functional baseline)",
    "O/e",
    "Imaging summary",
]

VTE_LINE = "Consider VTE prophylaxis if clinically appropriate — defer to parent team decision based on overall risk/benefit."

INFECTION_KEYWORDS = [
    "abscess", "infection", "discitis", "osteomyelitis", "wound", "fever", "sepsis", "shunt infection"
]

SPINAL_INFECTION_KEYWORDS = [
    "discitis", "vertebral osteomyelitis", "mscc", "spinal infection", "wound infection"
]

def needs_infection_prompts(text: str) -> bool:
    t = (text or "").lower()
    return any(k in t for k in INFECTION_KEYWORDS)

def needs_spinal_infection_prompts(text: str) -> bool:
    t = (text or "").lower()
    return any(k in t for k in SPINAL_INFECTION_KEYWORDS)
