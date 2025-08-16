
# PRAB (Predictive Referral Analysis for Brain & Spine) — Streamlit Starter

This repo contains a **minimal, rule-locked Streamlit app** to prototype PRAB's registrar-style triage workflow using your **August 2025 configuration**.

## What’s inside
- **Streamlit app** (`streamlit_app.py`) with the two-phase flow:
  1) Initial **Summary + Plan (missing data requests only)**
  2) After referrer update → **Updated Summary + Final Plan**
- **Locked rules** (`prab/config/rules_aug2025.md`) including:
  - Strict summary format
  - Plan behaviour constraints
  - Infection + spinal infection missing-data prompts (hard-wired)
  - CUH MDT mapping (incl. Skull Base & Pituitary)
  - Local spine routing (Bedford → Luton & Dunstable)
- **Rule-based engine** (`prab/engine/generate.py`) — deterministic placeholder (no API calls)
- **Config** (`prab/config/mdt_map.yaml`) — MDT pathways
- **Examples** (`prab/examples/`) — add de-identified referral JSON here (kept out of git by default)

## Quick start
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Notes
- This starter is **rule-based** to demonstrate the workflow. You can later replace `prab/engine/generate.py` with an LLM-backed implementation.
- Keep all **worked examples de-identified**. Do not commit patient identifiers, emails, or staff names.
- The plan section **never** contains ward advice, escalation protocols, or imaging interpretations — it only lists **actionable registrar steps**.
