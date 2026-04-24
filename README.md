# TxGemma Drug Property Predictor

A Claude Code skill and MCP server that predicts therapeutic properties of small molecules using Google DeepMind's [TxGemma](https://deepmind.google/models/gemma/txgemma/) deployed on Vertex AI.

Given a drug (by name or SMILES string), it can predict:

- **Safety & toxicity** — clinical toxicity, mutagenicity (AMES), carcinogenicity, hERG cardiotoxicity, DILI (liver injury), acute LD50
- **ADMET** — blood-brain barrier crossing, oral bioavailability, Caco-2 permeability, aqueous solubility, P-gp substrate
- **Metabolism** — CYP450 inhibition (1A2, 2C9, 2C19, 2D6, 3A4)
- **Clearance** — hepatocyte/microsome clearance, half-life, plasma protein binding, volume of distribution
- **Drug–protein binding affinity** — BindingDB Kd/Ki/IC50, DAVIS, KIBA
- **Antiviral activity** — HIV, SARS-CoV-2

A full catalog of all 66 supported tasks is in [`.claude/skills/txgemma-skill/references/tasks.md`](.claude/skills/txgemma-skill/references/tasks.md).

## How it works

This repo ships two ways to consume the TxGemma endpoint:

1. **Claude Code skill** (`.claude/skills/txgemma-skill/`) — auto-activates inside Claude Code when the user asks about a drug's safety, pharmacokinetics, or target binding. Claude picks the right TDC task, resolves SMILES from drug names, calls the endpoint, and interprets the result.
2. **MCP server** (`mcp_server.py`) — exposes the same predictions as [Model Context Protocol](https://modelcontextprotocol.io) tools (`check_toxicity`, `check_bbb`, `check_binding`, `run_any_task`, etc.). Use this from any MCP-compatible client.

Both use the same underlying Vertex AI endpoint.

---

## Prerequisites

- Python 3.10+
- A Google Cloud project with billing enabled
- [TxGemma deployed on Vertex AI Model Garden](https://console.cloud.google.com/vertex-ai/model-garden) in your project (the `txgemma-2b-predict` model is enough for the TDC tasks). Note the **project ID**, **region**, and **endpoint ID** — you'll need them below.
- [`gcloud` CLI](https://cloud.google.com/sdk/docs/install) **or** a service-account key (see [Authentication](#authentication))
- [Claude Code](https://claude.com/claude-code) (only if you want to use this as a skill)

## Installation

```bash
git clone https://github.com/<your-user>/txgemma-skilltest.git
cd txgemma-skilltest

pip install google-cloud-aiplatform google-auth requests
# MCP server only:
pip install mcp
```

## Configuration

Open both of these files and replace the placeholder values with **your** Vertex AI project/region/endpoint:

- `.claude/skills/txgemma-skill/scripts/predict.py`
- `mcp_server.py`

```python
PROJECT_ID = "your-gcp-project-id"
LOCATION = "us-central1"                 # the region your endpoint is in
ENDPOINT_ID = "your-vertex-endpoint-id"
```

---

## Authentication

Pick **one** of the two options below. The code auto-detects which one you've set up.

### Option A — `gcloud` CLI (recommended for local dev)

Easiest for a single developer on a trusted machine. No key files to manage.

```bash
gcloud auth application-default login
gcloud config set project your-gcp-project-id
```

This stores Application Default Credentials (ADC) in your user profile. The scripts will use them automatically when no `service-account.json` is present.

### Option B — Service account key (recommended for CI, servers, headless environments)

Use this if you can't run an interactive browser login, or you want a dedicated identity for this workload.

1. In GCP Console → **IAM & Admin → Service Accounts**, create a service account (e.g. `txgemma-client`).
2. Grant it the **Vertex AI User** role (`roles/aiplatform.user`) on your project.
3. Under **Keys**, create a new JSON key and download it.
4. Save the file as:
   ```
   .claude/skills/txgemma-skill/service-account.json
   ```

This path is already in `.gitignore` — do **not** commit the key.

The scripts check for this file first. If it exists, it takes precedence over `gcloud` ADC.

---

## Usage

### 1. As a Claude Code skill

Open this repo in Claude Code. The skill auto-activates when you ask about a drug. Examples:

> "Is aspirin hepatotoxic?"
>
> "Predict the blood-brain barrier permeability of metformin."
>
> "Which of ibuprofen, naproxen, and diclofenac has the lowest hERG risk?"

Claude reads `SKILL.md`, picks the right TDC task, resolves SMILES via PubChem if needed, runs the prediction, and interprets the `(A)` / `(B)` / numeric output for you.

### 2. As a CLI

```bash
# Look up SMILES for a drug by name
python .claude/skills/txgemma-skill/scripts/lookup_smiles.py "aspirin"

# Run a prediction — task name + JSON of placeholder replacements
python .claude/skills/txgemma-skill/scripts/predict.py ClinTox \
  '{"{Drug SMILES}": "CC(=O)OC1=CC=CC=C1C(=O)O"}'

# Drug-protein binding affinity
python .claude/skills/txgemma-skill/scripts/predict.py BindingDB_Kd \
  '{"{Drug SMILES}": "CCO", "{Target amino acid sequence}": "MKTLLILAVF..."}'
```

See `references/tasks.md` for the exact placeholder names each task expects.

### 3. As an MCP server

```bash
python mcp_server.py
```

Then register it in your MCP client's config. For Claude Desktop, add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "txgemma": {
      "command": "python",
      "args": ["C:/absolute/path/to/mcp_server.py"]
    }
  }
}
```

Exposed tools: `check_toxicity`, `check_mutagenicity`, `check_bbb`, `check_binding`, `check_liver_toxicity`, `lookup_drug_smiles`, `list_available_tasks`, `run_any_task`.

---

## Interpreting output

- **Classification tasks** — return `(A)` or `(B)`. The meaning is task-specific and listed in `references/tasks.md`. For example, on `ClinTox`: `(A)` = non-toxic, `(B)` = toxic.
- **Regression tasks** — return a numeric value (e.g. pKd, LD50, half-life). Units depend on the task.
- The 2B model emits short answers only — no chain-of-thought.

## Disclaimer

TxGemma predictions are **research-grade AI outputs**, not a substitute for laboratory validation, peer-reviewed evidence, or clinical judgment. Never use them as the basis for a real-world prescribing, dosing, or safety decision. Always validate with wet-lab assays and domain expertise before acting.

## Repo layout

```
txgemma-skilltest/
├── README.md
├── .gitignore
├── mcp_server.py                            # MCP server exposing TxGemma tools
└── .claude/
    └── skills/
        └── txgemma-skill/
            ├── SKILL.md                     # Instructions Claude Code reads
            ├── scripts/
            │   ├── predict.py               # Generic TDC task runner
            │   └── lookup_smiles.py         # Drug-name → SMILES via PubChem
            └── references/
                ├── tasks.md                 # Task catalog with placeholders
                └── tdc_prompts.json         # Raw TDC prompt templates
```

## Acknowledgements

- [TxGemma](https://deepmind.google/models/gemma/txgemma/) by Google DeepMind
- [Therapeutics Data Commons (TDC)](https://tdcommons.ai/) — task definitions and prompt templates
- [PubChem](https://pubchem.ncbi.nlm.nih.gov/) — SMILES lookup
