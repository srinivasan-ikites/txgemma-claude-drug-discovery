"""
Look up a drug's SMILES string from PubChem by name.

Usage:
    python scripts/lookup_smiles.py <drug_name>
"""
import sys
import requests


def lookup_smiles(drug_name):
    base = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{drug_name}"
    try:
        r = requests.get(f"{base}/property/CanonicalSMILES,MolecularFormula,MolecularWeight/JSON", timeout=15)
        if r.status_code == 200:
            props = r.json().get("PropertyTable", {}).get("Properties", [{}])[0]
            smiles = props.get("CanonicalSMILES")
            if smiles:
                return f"SMILES: {smiles}\nFormula: {props.get('MolecularFormula', '?')}\nWeight: {props.get('MolecularWeight', '?')}"
        r2 = requests.get(f"{base}/property/CanonicalSMILES/TXT", timeout=15)
        if r2.status_code == 200 and r2.text.strip():
            return f"SMILES: {r2.text.strip()}"
        return f"Not found: {drug_name}"
    except Exception as e:
        return f"Error: {e}"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    print(lookup_smiles(sys.argv[1]))
