import requests
import re

# ─────────────────────────────────────────
# Step 1: Get RxCUI ID from RxNorm
# ─────────────────────────────────────────
def get_rxcui(drug_name: str) -> str | None:
    """
    Fetches the RxNorm Concept Unique Identifier (RxCUI) for a given drug name.
    RxCUI is a standard ID used to identify drugs across medical databases.
    Returns the RxCUI string, or None if the drug is not found.
    """
    url = f"https://rxnav.nlm.nih.gov/REST/rxcui.json?name={drug_name}"
    response = requests.get(url)
    data = response.json()

    try:
        rxcui = data['idGroup']['rxnormId'][0]
        return rxcui
    except Exception:
        # Drug not found in RxNorm — return None
        return None


# ─────────────────────────────────────────
# Step 2: Get Interaction List from OpenFDA
# ─────────────────────────────────────────
def get_interactions_from_fda(drug_name: str) -> str | None:
    """
    Queries the OpenFDA drug label API to retrieve the 'drug_interactions'
    field for a given drug name.
    Returns the interactions text in lowercase, or None if unavailable.
    """
    url = f"https://api.fda.gov/drug/label.json?search=openfda.generic_name:{drug_name}&limit=1"
    response = requests.get(url)

    # Return None if the API call fails or returns an empty response
    if response.status_code != 200 or not response.text.strip():
        return None

    data = response.json()

    try:
        result = data['results'][0]
        # Extract the drug_interactions field from the FDA label
        interactions = result.get('drug_interactions', [''])[0]
        # Return as lowercase for case-insensitive matching later
        return interactions.lower()
    except Exception:
        return None


# ─────────────────────────────────────────
# Step 3: Check if Two Drugs Interact
# ─────────────────────────────────────────
def check_interaction(drug1: str, drug2: str) -> dict:
    """
    Checks for known interactions between two drugs using a bidirectional search:
      - Looks for drug2 mentioned in drug1's interaction list
      - Looks for drug1 mentioned in drug2's interaction list
    Returns a result dict with interaction status and a safety message.
    """
    print(f"\n🔍 Fetching interaction list for '{drug1}'...\n")

    # Fetch each drug's interaction text from the FDA label database
    interactions_of_drug1 = get_interactions_from_fda(drug1)
    interactions_of_drug2 = get_interactions_from_fda(drug2)

    found_in_drug1 = False
    found_in_drug2 = False

    # Check if drug2 is mentioned in drug1's interaction warnings
    if interactions_of_drug1 and drug2.lower() in interactions_of_drug1:
        found_in_drug1 = True

    # Check if drug1 is mentioned in drug2's interaction warnings
    if interactions_of_drug2 and drug1.lower() in interactions_of_drug2:
        found_in_drug2 = True

    # If either direction found an interaction, flag as dangerous
    if found_in_drug1 or found_in_drug2:
        return {
            "drug1": drug1,
            "drug2": drug2,
            "interactions_found": True,
            "severity": "⚠️ Interaction detected!",
            "message": f"Taking '{drug1}' and '{drug2}' together may be dangerous! Please consult your doctor."
        }
    else:
        return {
            "drug1": drug1,
            "drug2": drug2,
            "interactions_found": False,
            "message": f"✅ Appears safe — no known interaction found between '{drug1}' and '{drug2}'."
        }


# ─────────────────────────────────────────
# Entry Point — User Input
# ─────────────────────────────────────────
if __name__ == "__main__":
    # Prompt the user to enter two drug names for interaction checking
    drug1 = input("First medicine: ")
    drug2 = input("Second medicine: ")

    print("\n🔍 Checking for interactions...\n")
    result = check_interaction(drug1, drug2)

    print("─" * 40)
    if result['interactions_found']:
        print(f"⚠️  INTERACTION DETECTED!")
        print(f"💊 {result['drug1']} + {result['drug2']}")
        print(f"🔴 {result['message']}")
    else:
        print(f"✅ SAFE!")
        print(f"💊 {result['drug1']} + {result['drug2']}")
        print(f"🟢 {result['message']}")
    print("─" * 40)