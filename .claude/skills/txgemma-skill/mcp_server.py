"""
TxGemma MCP Server
Runs on your local machine and connects Claude to the Vertex AI endpoint.
"""
import json
import os
from mcp.server.fastmcp import FastMCP

# Create the MCP server
mcp = FastMCP("txgemma")

# Load prompt templates
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(SCRIPT_DIR, "tdc_prompts.json"), "r") as f:
    tdc_prompts = json.load(f)

# Vertex AI config
PROJECT_ID = "******"   
LOCATION = "*******"
ENDPOINT_ID = "*******"

def _call_vertex(prompt: str) -> str:
    """Internal function to call the Vertex AI endpoint."""
    from google.cloud import aiplatform
    
    aiplatform.init(project=PROJECT_ID, location=LOCATION)
    endpoint = aiplatform.Endpoint(
        f"projects/{PROJECT_ID}/locations/{LOCATION}/endpoints/{ENDPOINT_ID}"
    )
    response = endpoint.predict(instances=[{"prompt": prompt}])
    raw = response.predictions[0]
    if "Output:\n" in raw:
        return raw.split("Output:\n")[1].strip()
    return raw.strip()


@mcp.tool()
def check_toxicity(drug_smiles: str) -> str:
    """Check if a drug molecule is clinically toxic.
    
    Args:
        drug_smiles: The drug's SMILES string (molecular structure as text).
                     Example for aspirin: CC(=O)OC1=CC=CC=C1C(=O)O
    """
    prompt = tdc_prompts["ClinTox"].replace("{Drug SMILES}", drug_smiles)
    result = _call_vertex(prompt)
    if "(A)" in result:
        return f"Prediction: NOT TOXIC. The molecule {drug_smiles} is predicted to be non-toxic in clinical trial settings."
    elif "(B)" in result:
        return f"Prediction: TOXIC. The molecule {drug_smiles} is predicted to be clinically toxic."
    return f"Raw prediction: {result}"


@mcp.tool()
def check_mutagenicity(drug_smiles: str) -> str:
    """Check if a drug molecule is mutagenic (can damage DNA).
    
    Args:
        drug_smiles: The drug's SMILES string.
    """
    prompt = tdc_prompts["AMES"].replace("{Drug SMILES}", drug_smiles)
    result = _call_vertex(prompt)
    if "(A)" in result:
        return f"Prediction: NOT MUTAGENIC. The molecule is predicted to not damage DNA."
    elif "(B)" in result:
        return f"Prediction: MUTAGENIC. The molecule is predicted to potentially damage DNA."
    return f"Raw prediction: {result}"


@mcp.tool()
def check_bbb(drug_smiles: str) -> str:
    """Check if a drug molecule can cross the blood-brain barrier.
    
    Args:
        drug_smiles: The drug's SMILES string.
    """
    prompt = tdc_prompts["BBB_Martins"].replace("{Drug SMILES}", drug_smiles)
    result = _call_vertex(prompt)
    if "(A)" in result:
        return f"Prediction: CAN CROSS. The molecule is predicted to cross the blood-brain barrier."
    elif "(B)" in result:
        return f"Prediction: CANNOT CROSS. The molecule is predicted to not cross the blood-brain barrier."
    return f"Raw prediction: {result}"


@mcp.tool()
def check_binding(drug_smiles: str, protein_sequence: str) -> str:
    """Check how strongly a drug molecule binds to a protein target.
    This is the most important tool for Dr. Bansal's IRD research.
    
    Args:
        drug_smiles: The drug's SMILES string.
        protein_sequence: The target protein's amino acid sequence (e.g., MKTLLILAVF...).
    """
    # Find the right binding task name
    binding_task = None
    for task in tdc_prompts:
        if "BindingDB_kd" in task.lower() or "BindingDB_Kd" in task.lower():
            binding_task = task
            break
    if not binding_task:
        # Try alternative names
        for task in tdc_prompts:
            if "binding" in task.lower() and "kd" in task.lower():
                binding_task = task
                break
    if not binding_task:
        return "Error: Could not find a binding affinity task in the prompts file."
    
    prompt = tdc_prompts[binding_task]
    prompt = prompt.replace("{Drug SMILES}", drug_smiles)
    prompt = prompt.replace("{Target amino acid sequence}", protein_sequence)
    result = _call_vertex(prompt)
    return f"Binding affinity prediction for drug against target protein: {result} (higher value = stronger binding)"


@mcp.tool()
def check_liver_toxicity(drug_smiles: str) -> str:
    """Check if a drug causes liver injury (DILI - Drug-Induced Liver Injury).
    
    Args:
        drug_smiles: The drug's SMILES string.
    """
    prompt = tdc_prompts["DILI"].replace("{Drug SMILES}", drug_smiles)
    result = _call_vertex(prompt)
    if "(A)" in result:
        return f"Prediction: NO LIVER INJURY. The molecule is predicted to not cause drug-induced liver injury."
    elif "(B)" in result:
        return f"Prediction: LIVER INJURY RISK. The molecule is predicted to potentially cause liver injury."
    return f"Raw prediction: {result}"


@mcp.tool()
def run_any_task(task_name: str, inputs: str) -> str:
    """Run any TxGemma prediction task by name. Use this for tasks not covered by the other tools.
    
    Args:
        task_name: The exact TDC task name (e.g., "ClinTox", "hERG", "AMES").
        inputs: JSON string of placeholder-value pairs. 
                Example: {"'{Drug SMILES}'": "CC(=O)OC1=CC=CC=C1C(=O)O"}
    """
    if task_name not in tdc_prompts:
        available = [t for t in sorted(tdc_prompts.keys()) if not t.startswith("ToxCast")]
        return f"Task '{task_name}' not found. Available tasks (excluding ToxCast): {', '.join(available)}"
    
    prompt = tdc_prompts[task_name]
    try:
        input_dict = json.loads(inputs)
        for placeholder, value in input_dict.items():
            prompt = prompt.replace(placeholder, value)
    except json.JSONDecodeError:
        return "Error: inputs must be a valid JSON string."
    
    result = _call_vertex(prompt)
    return f"Task {task_name} result: {result}"


# @mcp.tool()
# def lookup_drug_smiles(drug_name: str) -> str:
#     """Look up the SMILES string for any drug by its name using PubChem database.
#     Use this tool when you need the SMILES string for a drug but only have its name.
#     After getting the SMILES, you can pass it to other tools like check_toxicity.
    
#     Args:
#         drug_name: The name of the drug (e.g., "aspirin", "metformin", "dexamethasone")
#     """
#     import requests
    
#     try:
#         url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{drug_name}/property/CanonicalSMILES,MolecularFormula,MolecularWeight,IUPACName/JSON"
#         response = requests.get(url, timeout=10)
        
#         if response.status_code == 200:
#             data = response.json()
#             props = data["PropertyTable"]["Properties"][0]
#             smiles = props.get("CanonicalSMILES", "Unknown")
#             formula = props.get("MolecularFormula", "Unknown")
#             weight = props.get("MolecularWeight", "Unknown")
#             iupac = props.get("IUPACName", "Unknown")
            
#             return (
#                 f"Drug: {drug_name}\n"
#                 f"SMILES: {smiles}\n"
#                 f"Molecular Formula: {formula}\n"
#                 f"Molecular Weight: {weight}\n"
#                 f"IUPAC Name: {iupac}\n"
#                 f"\nYou can now use this SMILES string with other tools "
#                 f"like check_toxicity, check_binding, etc."
#             )
#         elif response.status_code == 404:
#             return f"Drug '{drug_name}' not found in PubChem. Try an alternate name or provide the SMILES string directly."
#         else:
#             return f"Error querying PubChem: HTTP {response.status_code}"
#     except Exception as e:
#         return f"Error looking up drug: {str(e)}"



@mcp.tool()
def lookup_drug_smiles(drug_name: str) -> str:
    """Look up the SMILES string for any drug by its name using PubChem database.
    Use this tool when you need the SMILES string for a drug but only have its name.
    After getting the SMILES, you can pass it to other tools like check_toxicity.
    
    Args:
        drug_name: The name of the drug (e.g., "aspirin", "metformin", "dexamethasone")
    """
    import requests
    
    try:
        # Method 1: Direct property lookup
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{drug_name}/property/CanonicalSMILES,MolecularFormula,MolecularWeight,IUPACName/JSON"
        response = requests.get(url, timeout=15)
        
        smiles = None
        formula = "Unknown"
        weight = "Unknown"
        iupac = "Unknown"
        
        if response.status_code == 200:
            data = response.json()
            props = data.get("PropertyTable", {}).get("Properties", [{}])[0]
            smiles = props.get("CanonicalSMILES")
            formula = props.get("MolecularFormula", "Unknown")
            weight = props.get("MolecularWeight", "Unknown")
            iupac = props.get("IUPACName", "Unknown")
        
        # Method 2: If SMILES not found, try separate SMILES-only call
        if not smiles:
            url2 = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{drug_name}/property/CanonicalSMILES/TXT"
            response2 = requests.get(url2, timeout=15)
            if response2.status_code == 200:
                smiles = response2.text.strip()
        
        if smiles:
            return (
                f"Drug: {drug_name}\n"
                f"SMILES: {smiles}\n"
                f"Molecular Formula: {formula}\n"
                f"Molecular Weight: {weight}\n"
                f"IUPAC Name: {iupac}\n"
                f"\nYou can now use the SMILES string '{smiles}' with other tools "
                f"like check_toxicity, check_binding, etc."
            )
        else:
            return (
                f"Could not retrieve SMILES for '{drug_name}' from PubChem. "
                f"The drug exists (Formula: {formula}, Weight: {weight}) but "
                f"SMILES was not returned. Please provide the SMILES string directly, "
                f"or try an alternate drug name."
            )
            
    except requests.exceptions.Timeout:
        return f"PubChem request timed out for '{drug_name}'. Please try again."
    except Exception as e:
        return f"Error looking up drug: {str(e)}"
    
    
@mcp.tool()
def list_available_tasks() -> str:
    """List all available TxGemma prediction tasks, grouped by category."""
    categories = {
        "Safety & Toxicity": ["ClinTox", "AMES", "DILI", "hERG", "hERG_Karim", "Carcinogens_Lagunin", "LD50_Zhu", "Skin_Reaction"],
        "Absorption": ["BBB_Martins", "Bioavailability_Ma", "Caco2_Wang", "HIA_Hou", "PAMPA_NCATS", "Pgp_Broccatelli", "Solubility_AqSolDB", "Lipophilicity_AstraZeneca"],
        "Metabolism": ["CYP1A2_Veith", "CYP2C9_Veith", "CYP2C19_Veith", "CYP2D6_Veith", "CYP3A4_Veith"],
        "Clearance": ["Clearance_Hepatocyte_AZ", "Clearance_Microsome_AZ", "Half_Life_Obach", "PPBR_AZ", "VDss_Lombardo"],
        "Drug-Protein Binding": ["BindingDB_kd", "BindingDB_ki", "BindingDB_ic50", "DAVIS", "KIBA"],
        "Antiviral": ["HIV", "SARSCOV2_3CLPro_Diamond", "SARSCoV2_Vitro_Touret"],
    }
    
    result = "Available TxGemma Tasks:\n\n"
    for category, tasks in categories.items():
        valid = [t for t in tasks if t in tdc_prompts]
        if valid:
            result += f"**{category}:**\n"
            for t in valid:
                result += f"  - {t}\n"
            result += "\n"
    
    result += f"\nTotal tasks available: {len(tdc_prompts)} (including {len([t for t in tdc_prompts if t.startswith('ToxCast')])} ToxCast subtasks)"
    return result


if __name__ == "__main__":
    mcp.run(transport="stdio")