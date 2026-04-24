---
name: txgemma-skill
description: Predict drug properties (toxicity, ADMET, blood-brain barrier crossing, mutagenicity, carcinogenicity, drug-protein binding affinity, metabolism, clearance) using Google DeepMind's TxGemma model on Vertex AI. Use whenever the user asks about a drug molecule's safety, pharmacokinetics, target binding, or wants to screen drug candidates. Accepts SMILES strings or common drug names.
---

# TxGemma Drug Discovery

Predict therapeutic properties of small molecules using TxGemma deployed on Vertex AI.

## When to use

Trigger this skill when the user mentions:
- A drug name, SMILES string, or molecule and asks about its properties
- Toxicity, mutagenicity, carcinogenicity, liver/cardiac safety, hERG
- ADMET: absorption, distribution, metabolism, excretion
- Blood-brain barrier, bioavailability, solubility, permeability
- Drug-target binding affinity (Kd, Ki, IC50) against a protein sequence
- Screening multiple candidates for any of the above

## Combined reasoning

Claude can combine its own medical knowledge with TxGemma predictions.
For example, if the user asks "what drugs could help with CERKL mutations?":
1. First, use your own medical knowledge to identify candidate drugs
2. Then, use this skill to run safety/binding predictions on those candidates
3. Present both the reasoning (why these drugs were chosen) and the 
   predictions (safety data) together in the final response

This two-step approach is expected and encouraged. Do not limit yourself 
to only running predictions — provide medical context and interpretation 
alongside TxGemma results.

## Workflow

### 1. Pick the task
Read `references/tasks.md` to map the user's question to a TDC task name (e.g. "is this toxic?" → `ClinTox`, "binds this protein?" → `BindingDB_Kd`). The file lists all 66 tasks with their input placeholders.

### 2. Gather inputs
- **SMILES**: if the user gave one, use it. If they gave a drug name, run:
  ```bash
  python scripts/lookup_smiles.py "aspirin"
  ```
- **Protein sequence**: required for binding tasks; the user must supply it.
- **Other placeholders**: check `references/tasks.md` for the exact placeholder strings (e.g. `{Drug SMILES}`, `{Target amino acid sequence}`).

### 3. Run the prediction
```bash
python scripts/predict.py <TaskName> '<json_replacements>'
```
Example:
```bash
python scripts/predict.py ClinTox '{"{Drug SMILES}": "CC(=O)OC1=CC=CC=C1C(=O)O"}'
python scripts/predict.py BindingDB_Kd '{"{Drug SMILES}": "CCO", "{Target amino acid sequence}": "MKTLLILAVF..."}'
```

### 4. Interpret and present
- `(A)` / `(B)` are classification answers — translate them per the task definition in `references/tasks.md` (e.g. ClinTox: A = non-toxic, B = toxic).
- Numeric outputs are regression values (binding affinity, LD50, etc.) — state units where known.
- Always include:
  1. What was tested (drug name + SMILES)
  2. The task in plain English
  3. The translated result
  4. Disclaimer: *"This is an AI-based prediction from TxGemma and should be validated by laboratory testing before any clinical decisions."*

### 5. Screening multiple drugs
Loop over candidates by calling `scripts/predict.py` once per drug, then summarize results in a table.

## Setup requirements
- Google Cloud auth — either:
  - A service account key at `<skill>/service-account.json`, **or**
  - Application Default Credentials via `gcloud auth application-default login`.
- Python: `pip install google-cloud-aiplatform google-auth requests`
- Vertex AI endpoint must be deployed (config is hardcoded in `scripts/predict.py`)

## Files
- `scripts/predict.py` — runs any TDC task on the Vertex endpoint
- `scripts/lookup_smiles.py` — drug-name → SMILES via PubChem
- `references/tasks.md` — full task catalog with placeholders and meaning
- `references/tdc_prompts.json` — raw prompt templates (loaded by predict.py)
<!-- 
## Notes
- The 2B model returns short answers only — no chain-of-thought.
- If a prediction call fails, verify the endpoint is still active in Google Cloud Console → Vertex AI → Endpoints. -->
