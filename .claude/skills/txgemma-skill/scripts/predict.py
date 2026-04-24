"""
TxGemma prediction runner.

Usage:
    python scripts/predict.py <task_name> '<json_replacements>'

Example:
    python scripts/predict.py ClinTox '{"{Drug SMILES}": "CC(=O)OC1=CC=CC=C1C(=O)O"}'
"""
import json
import os
import sys

PROJECT_ID = "******"   
LOCATION = "*******"
ENDPOINT_ID = "*******"

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS_PATH = os.path.join(SKILL_DIR, "references", "tdc_prompts.json")
SERVICE_ACCOUNT_PATH = os.path.join(SKILL_DIR, "service-account.json")


def predict(task_name, replacements):
    """Run a TxGemma TDC task. Returns the raw model output string.

    Auth:
      - If <skill>/service-account.json is present, it is used.
      - Otherwise, Application Default Credentials are used
        (run `gcloud auth application-default login` first).
    """
    from google.cloud import aiplatform

    with open(PROMPTS_PATH, "r") as f:
        tdc_prompts = json.load(f)

    if task_name not in tdc_prompts:
        return f"Error: Task '{task_name}' not found. See references/tasks.md for valid names."

    prompt = tdc_prompts[task_name]
    for placeholder, value in replacements.items():
        prompt = prompt.replace(placeholder, value)

    endpoint_path = f"projects/{PROJECT_ID}/locations/{LOCATION}/endpoints/{ENDPOINT_ID}"

    if os.path.isfile(SERVICE_ACCOUNT_PATH):
        from google.oauth2 import service_account
        credentials = service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_PATH,
            scopes=["https://www.googleapis.com/auth/cloud-platform"],
        )
        aiplatform.init(project=PROJECT_ID, location=LOCATION, credentials=credentials)
        endpoint = aiplatform.Endpoint(endpoint_path, credentials=credentials)
    else:
        aiplatform.init(project=PROJECT_ID, location=LOCATION)
        endpoint = aiplatform.Endpoint(endpoint_path)

    response = endpoint.predict(instances=[{"prompt": prompt}])
    raw = response.predictions[0]
    return raw.split("Output:\n")[1].strip() if "Output:\n" in raw else raw.strip()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    task = sys.argv[1]
    repl = json.loads(sys.argv[2])
    print(predict(task, repl))
