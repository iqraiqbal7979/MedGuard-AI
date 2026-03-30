import requests
import sys
import os

sys.path.append(os.path.dirname(__file__))
from drug_checker import check_interaction

# ─────────────────────────────────────────
# Step 1: Get Drug Class / Type
# ─────────────────────────────────────────
def get_drug_class(drug_name: str) -> dict | None:
    """
    Queries the FDA API to retrieve the pharmacological class
    and substance name for a given drug.
    Returns a dict with 'drug_class' and 'substance', or None if not found.
    """
    print(f"🔍 Searching drug class for '{drug_name}'...")

    url = f"https://api.fda.gov/drug/label.json?search=openfda.generic_name:{drug_name}&limit=1"

    try:
        response = requests.get(url, timeout=5)
        data = response.json()

        result = data['results'][0]['openfda']

        # Extract pharmacological class and substance name from FDA response
        drug_class = result.get('pharm_class_epc', ['Unknown'])[0]
        substance  = result.get('substance_name', [drug_name])[0]

        return {
            "drug_class": drug_class,
            "substance":  substance
        }

    except Exception:
        # Return None if the API call fails or data is missing
        return None


# ─────────────────────────────────────────
# Step 2: Find Drugs in the Same Class
# ─────────────────────────────────────────
def get_alternatives(drug_name: str) -> list:
    """
    Finds other drugs that belong to the same pharmacological class
    as the given drug by querying the FDA API.
    Falls back to a hardcoded list if the API call fails.
    """
    print(f"\n💊 Searching alternatives for '{drug_name}'...")

    # First get the drug class of the target drug
    drug_info = get_drug_class(drug_name)

    if not drug_info:
        print(f"❌ Could not find information for '{drug_name}'!")
        return []

    drug_class = drug_info['drug_class']
    print(f"📋 Drug class: {drug_class}")

    # Encode the drug class string for safe use in the URL query
    drug_class_encoded = drug_class.replace(' ', '+').replace('[', '').replace(']', '')

    url = f"https://api.fda.gov/drug/label.json?search=openfda.pharm_class_epc:\"{drug_class_encoded}\"&limit=8"

    try:
        response = requests.get(url, timeout=5)
        data = response.json()

        alternatives = []
        for result in data['results']:
            try:
                name = result['openfda']['generic_name'][0].lower()
                # Exclude the original drug and avoid duplicates
                if name != drug_name.lower() and name not in alternatives:
                    alternatives.append(name)
            except Exception:
                continue  # Skip entries with missing or malformed data

        return alternatives

    except Exception as e:
        print(f"API Error: {e}")

        # Fallback — use a hardcoded alternatives map when the API is unavailable
        manual = {
            "aspirin":   ["ibuprofen", "naproxen", "celecoxib", "diclofenac"],
            "warfarin":  ["apixaban", "rivaroxaban", "dabigatran"],
            "ibuprofen": ["naproxen", "celecoxib", "aspirin"],
            "metformin": ["glipizide", "sitagliptin"]
        }

        return manual.get(drug_name.lower(), [])


# ─────────────────────────────────────────
# Step 3: Filter for Safe Alternatives
# ─────────────────────────────────────────
def find_safe_alternatives(drug_to_replace: str, other_drug: str) -> None:
    """
    Finds alternatives for 'drug_to_replace' that are safe to use
    alongside 'other_drug' (i.e., no known drug-drug interactions).
    Prints a final report of safe and unsafe alternatives.
    """
    print(f"\n🔍 Finding safe alternatives for '{drug_to_replace}'...")
    print(f"   (Must be safe to use with '{other_drug}')")
    print("─" * 40)

    # Get the list of candidate alternatives from the FDA API
    alternatives = get_alternatives(drug_to_replace)

    if not alternatives:
        print(f"❌ No alternatives found!")
        return

    print(f"\n📋 Candidate alternatives: {alternatives}")
    print("\n🔍 Checking safety of each alternative...")
    print("─" * 40)

    safe_alternatives   = []
    unsafe_alternatives = []

    for alt in alternatives:
        # Check if this alternative interacts with the other drug the patient is taking
        result = check_interaction(alt, other_drug)

        if result.get('interactions_found'):
            unsafe_alternatives.append(alt)
            print(f"❌ {alt} — Unsafe! (Interacts with {other_drug})")
        elif 'error' not in result:
            safe_alternatives.append(alt)
            print(f"✅ {alt} — Safe!")

    # ── Final Report ──────────────────────────────────────────────────────────
    print("\n" + "═" * 40)
    print(f"💊 ALTERNATIVES FOR: {drug_to_replace.upper()}")
    print("═" * 40)

    if safe_alternatives:
        print(f"\n✅ SAFE ALTERNATIVES:")
        for i, alt in enumerate(safe_alternatives, 1):
            print(f"   {i}. {alt}")
    else:
        print(f"\n❌ No safe alternatives found!")

    if unsafe_alternatives:
        print(f"\n⚠️  UNSAFE (avoid these):")
        for alt in unsafe_alternatives:
            print(f"   ❌ {alt}")

    print("═" * 40)
    print("⚠️  Note: Always consult your doctor before changing medications!")


# ─────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("💊 Medicine Alternatives Finder")
    print("─" * 40)

    # Prompt the user for the drug they want to replace and the one they are already taking
    drug1 = input("Which medicine do you want to replace? ")
    drug2 = input("Which medicine are you already taking? ")

    find_safe_alternatives(drug1, drug2)