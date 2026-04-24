# TxGemma + Claude: AI-Powered Drug Discovery

Connect [Google DeepMind's TxGemma](https://ai.google.dev/gemma/docs/txgemma) to [Claude](https://claude.ai) for conversational drug discovery and molecular property prediction.

Ask questions in plain English like *"Is citicoline safe for retinal neuroprotection?"* — the system looks up the molecule, runs predictions through TxGemma on Vertex AI, and returns interpreted results with medical context.

## What this does

TxGemma is a therapeutic AI model trained on **7 million lab experiments** from the [Therapeutics Data Commons](https://tdcommons.ai/). It predicts drug properties like toxicity, binding affinity, and ADMET characteristics — but it only accepts structured molecular inputs (SMILES strings) and returns raw codes like `(A)` or `(B)`.

This project makes TxGemma **conversational** by connecting it to Claude through two integration methods:

| Method | How it works | Best for |
|--------|--------------|----------|
| **Claude Skill** | Claude Code reads `SKILL.md` and runs the prediction scripts directly | Development, flexibility, Claude Code users |
| **MCP Server** | A local server exposes TxGemma as tools via Model Context Protocol | Claude Desktop, programmatic clients |

## Capabilities

- **300+ prediction tasks** — toxicity, mutagenicity, DILI, hERG, BBB, binding affinity, ADMET, CYP metabolism, and more
- **Drug-name resolution** — say "aspirin" instead of memorizing SMILES strings (via PubChem)
- **Multi-drug screening** — compare safety profiles across multiple candidates
- **Drug–protein binding** — predict affinity given a target protein sequence
- **Medical context** — Claude layers clinical interpretation on top of the raw predictions
- **Three input patterns** — single drug, drug + protein, and drug combinations

## Prerequisites

- Python 3.10+
- A Google Cloud project with billing enabled and Vertex AI enabled
- TxGemma (2B / 9B / 27B) deployed on Vertex AI Model Garden. Note your **project ID**, **region**, and **endpoint ID**
- [`gcloud` CLI](https://cloud.google.com/sdk/docs/install) **or** a service-account key (see [Authentication](#authentication))
- [Claude Code](https://claude.com/claude-code) and/or [Claude Desktop](https://claude.ai/download) depending on which integration you want

## Quick start

### 1. Clone and install dependencies

```bash
git clone https://github.com/srinivasan-ikites/txgemma-claude-drug-discovery.git
cd txgemma-claude-drug-discovery

pip install google-cloud-aiplatform google-auth requests
# Only needed for the MCP server:
pip install mcp
```

### 2. Configure your Vertex AI endpoint

Open **both** of these files and replace the placeholder values (`*******`) with your own project / region / endpoint:

- `.claude/skills/txgemma-skill/scripts/predict.py`
- `.claude/skills/txgemma-skill/mcp_server.py`

```python
PROJECT_ID = "your-gcp-project-id"
LOCATION = "us-central1"                 # the region your endpoint is in
ENDPOINT_ID = "your-vertex-endpoint-id"
```

### 3. Authentication

Pick **one** of the two options below. The code auto-detects which one you've set up.

#### Option A — `gcloud` CLI (recommended for local dev)

Easiest for a single developer on a trusted machine. No key files to manage.

```bash
gcloud auth application-default login
gcloud config set project your-gcp-project-id
```

This stores Application Default Credentials (ADC) in your user profile. The scripts use them automatically when no `service-account.json` is present.

#### Option B — Service account key (recommended for CI, servers, headless environments)

Use this if you can't run an interactive browser login, or you want a dedicated identity for this workload.

1. In GCP Console → **IAM & Admin → Service Accounts**, create a service account (e.g. `txgemma-client`).
2. Grant it the **Vertex AI User** role (`roles/aiplatform.user`).
3. Under **Keys**, create a new JSON key and download it.
4. Save the file as:
   ```
   .claude/skills/txgemma-skill/service-account.json
   ```

This path is already in `.gitignore` — **do not commit the key**.

The scripts check for this file first. If it exists, it takes precedence over `gcloud` ADC.

### 4. Pick your integration

#### Option A — Claude Skill (Claude Code)

The skill already lives at `.claude/skills/txgemma-skill/`, so opening this repo in Claude Code auto-activates it. Then just ask:

> *"Is metformin toxic? Run a full ADMET screen."*

To make the skill available **globally** in Claude Code (outside this repo), copy or symlink it:

```bash
# macOS / Linux
cp -r .claude/skills/txgemma-skill ~/.claude/skills/

# Windows (PowerShell)
Copy-Item -Recurse .claude\skills\txgemma-skill $HOME\.claude\skills\
```

#### Option B — MCP Server (Claude Desktop or any MCP client)

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "txgemma": {
      "command": "python",
      "args": ["/absolute/path/to/txgemma-claude-drug-discovery/.claude/skills/txgemma-skill/mcp_server.py"]
    }
  }
}
```

Restart Claude Desktop and ask: *"Is metformin toxic?"*

Exposed tools: `check_toxicity`, `check_mutagenicity`, `check_bbb`, `check_binding`, `check_liver_toxicity`, `lookup_drug_smiles`, `list_available_tasks`, `run_any_task`.

## How it works

```
 Doctor: "Is citicoline safe for retinal use?"
         │
         ▼
  ┌───────────────┐
  │    Claude     │  Understands the question, picks the right
  │  (Anthropic)  │  TDC task, writes medical interpretation
  └───────┬───────┘
          │  calls skill / MCP tool
          ▼
  ┌───────────────┐
  │   This repo   │  Loads the TDC prompt template, inserts
  │ (skill / MCP) │  the SMILES, calls Vertex AI
  └───────┬───────┘
          │  molecular prompt
          ▼
  ┌───────────────┐
  │    TxGemma    │  Evaluates the molecule against ~7M training
  │  (Vertex AI)  │  examples, returns a short prediction "(A)"
  └───────┬───────┘
          │  "(A)" — not toxic
          ▼
  Claude translates → "Citicoline is predicted non-toxic, with a
  clean safety profile suitable for neuroprotective use..."
```

## Supported tasks

| Category | Example tasks | Input |
|----------|---------------|-------|
| Safety & toxicity | ClinTox, AMES, DILI, hERG, LD50 | Drug SMILES |
| Absorption | BBB, Bioavailability, Caco2, HIA, PAMPA | Drug SMILES |
| Metabolism | CYP1A2, CYP2C9, CYP2D6, CYP3A4 | Drug SMILES |
| Clearance | Hepatocyte, Microsome, Half-life, PPBR | Drug SMILES |
| Binding | BindingDB Kd / Ki / IC50, DAVIS, KIBA | Drug SMILES + Protein |
| Drug combos | DrugComb (Bliss, CSS, HSA, Loewe, ZIP) | Drug 1 + Drug 2 + Cell line |
| CRISPR | Leenay (5 metrics) | Guide sequence |

Full catalog (66 primary tasks + 300 ToxCast subtasks) is in [`.claude/skills/txgemma-skill/references/tasks.md`](.claude/skills/txgemma-skill/references/tasks.md).

## Repo structure

```
txgemma-claude-drug-discovery/
├── README.md
├── .gitignore
├── build_doc.js                    # Node.js script that generates the demo doc below
├── Citicoline_IRD_Analysis.docx    # Worked example: citicoline vs VPA for IRD
└── .claude/
    └── skills/
        └── txgemma-skill/
            ├── SKILL.md            # Instructions Claude Code reads to activate the skill
            ├── mcp_server.py       # MCP server — 8 tools
            ├── scripts/
            │   ├── predict.py      # Generic TDC task runner
            │   └── lookup_smiles.py  # Drug-name → SMILES via PubChem
            └── references/
                ├── tasks.md        # Task catalog with placeholders
                └── tdc_prompts.json  # Raw TDC prompt templates
```

## Running predictions from the CLI

Handy for scripting and smoke tests outside Claude:

```bash
# Drug-name → SMILES
python .claude/skills/txgemma-skill/scripts/lookup_smiles.py "aspirin"

# Single-drug task
python .claude/skills/txgemma-skill/scripts/predict.py ClinTox \
  '{"{Drug SMILES}": "CC(=O)OC1=CC=CC=C1C(=O)O"}'

# Drug–protein binding affinity
python .claude/skills/txgemma-skill/scripts/predict.py BindingDB_Kd \
  '{"{Drug SMILES}": "CCO", "{Target amino acid sequence}": "MKTLLILAVF..."}'
```

See `references/tasks.md` for the exact placeholder names each task expects.

## Cost

TxGemma is **open source**. You pay only for GPU compute on Vertex AI:

| Model | GPU | ≈ Cost/hour (INR) | ≈ Cost/hour (USD) |
|-------|-----|-------------------|-------------------|
| 2B-Predict | NVIDIA L4 | ₹125 | $1.50 |
| 9B-Predict | NVIDIA L4 | ₹125 | $1.50 |
| 27B-Predict | NVIDIA A100 | ₹290 | $3.40 |

Deploy only when needed and undeploy when done — a typical 2–3 hour research session costs ₹250–375 (~$3–4.50). Figures are indicative; check current Vertex AI pricing for your region.

## Limitations

- **No blood-retinal barrier task** — only BBB is available (a real gap for ophthalmic research)
- **2B model gives predictions only** — no chain-of-thought (Claude provides the context layer)
- **Cold start delay** — first call after (re)deployment can take 3–6 minutes
- **Not a clinical tool** — predictions are for research screening, never patient care
- Requires a live Vertex AI endpoint (GPU costs apply while deployed)

## Built with

- [TxGemma](https://ai.google.dev/gemma/docs/txgemma) — Google DeepMind's therapeutic AI model
- [Claude](https://claude.ai) — Anthropic's AI assistant
- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) — Anthropic's tool integration standard
- [Vertex AI](https://cloud.google.com/vertex-ai) — Google Cloud's ML platform
- [PubChem](https://pubchem.ncbi.nlm.nih.gov/) — NIH's chemical compound database
- [Therapeutics Data Commons](https://tdcommons.ai/) — benchmark datasets for drug discovery

## Disclaimer

This project is for **research and educational purposes only**. All predictions are computational and must be validated through laboratory testing before any clinical or prescribing decisions. This is not a medical device and must not be used for patient care.

## License

MIT.
