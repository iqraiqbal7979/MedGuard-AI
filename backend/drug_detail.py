import requests


# ─────────────────────────────────────────
# Fetch Complete Medicine Details from OpenFDA
# ─────────────────────────────────────────
def get_medicine_detail(drug_name: str) -> dict:
    """
    Queries the OpenFDA drug label API to retrieve comprehensive
    information about a given drug, including usage, dosage,
    warnings, side effects, and active ingredients.
    Returns a structured dict, or a dict with an 'error' key if the lookup fails.
    """
    url = f"https://api.fda.gov/drug/label.json?search=openfda.generic_name:{drug_name}&limit=1"
    response = requests.get(url)

    # Return an error dict if the API call fails or returns an empty body
    if response.status_code != 200 or not response.text.strip():
        return {"error": f"Could not retrieve details for '{drug_name}'!"}

    data = response.json()

    try:
        result = data['results'][0]

        # Helper: safely extract the first value of a label field,
        # or return 'Not available' if the field is missing or empty
        def get_field(field: str) -> str:
            value = result.get(field, ['Not available'])
            return value[0] if value else 'Not available'

        # Build a structured dictionary of all relevant medical information
        medicine_info = {
            "name"        : drug_name.upper(),
            "purpose"     : get_field('purpose'),
            "usage"       : get_field('indications_and_usage'),
            "dosage"      : get_field('dosage_and_administration'),
            "warnings"    : get_field('warnings'),
            "do_not_use"  : get_field('do_not_use'),
            "ask_doctor"  : get_field('ask_doctor'),
            "stop_use"    : get_field('stop_use'),
            "pregnancy"   : get_field('pregnancy_or_breast_feeding'),
            "side_effects": get_field('adverse_reactions'),
            "ingredients" : get_field('active_ingredient'),
        }

        return medicine_info

    except Exception:
        # Return an error if the response structure is unexpected or malformed
        return {"error": f"Could not process data for '{drug_name}'!"}


# ─────────────────────────────────────────
# Print Medicine Details to Console
# ─────────────────────────────────────────
def print_medicine_detail(info: dict) -> None:
    """
    Prints a formatted summary of medicine details to the console.
    Each field is truncated to a readable length.
    Displays an error message if the info dict contains an 'error' key.
    """
    if "error" in info:
        print(f"\n❌ Error: {info['error']}")
        return

    print("\n" + "═" * 50)
    print(f"💊 MEDICINE: {info['name']}")
    print("═" * 50)

    print(f"\n📋 PURPOSE")
    print(f"   {info['purpose'][:200]}")

    print(f"\n💡 USAGE")
    print(f"   {info['usage'][:300]}")

    print(f"\n📏 DOSAGE")
    print(f"   {info['dosage'][:300]}")

    print(f"\n⚠️  WARNINGS")
    print(f"   {info['warnings'][:300]}")

    print(f"\n🚫 DO NOT USE IF")
    print(f"   {info['do_not_use'][:200]}")

    print(f"\n👨‍⚕️ ASK DOCTOR IF")
    print(f"   {info['ask_doctor'][:200]}")

    print(f"\n🛑 STOP USE IF")
    print(f"   {info['stop_use'][:200]}")

    print(f"\n🤰 PREGNANCY WARNING")
    print(f"   {info['pregnancy'][:200]}")

    print(f"\n💊 ACTIVE INGREDIENTS")
    print(f"   {info['ingredients'][:200]}")

    print("\n" + "═" * 50)


# ─────────────────────────────────────────
# Entry Point — User Input
# ─────────────────────────────────────────
if __name__ == "__main__":
    # Prompt the user to enter a drug name and display its full details
    drug_name = input("Enter medicine name: ")
    print("\n🔍 Fetching details...\n")

    info = get_medicine_detail(drug_name)
    print_medicine_detail(info)