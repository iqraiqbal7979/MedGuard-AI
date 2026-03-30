import easyocr
import cv2
import numpy as np
from PIL import Image
import sys
import os
import requests

# drug_checker import karo
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
from drug_checker import check_interaction

# ─────────────────────────────────────────
# Step 1: Image ko better banana
# ─────────────────────────────────────────
def preprocess_image(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, h=10)
    enhanced = cv2.equalizeHist(denoised)
    return enhanced

# ─────────────────────────────────────────
# Step 2: Image se text nikalo
# ─────────────────────────────────────────
def extract_text(image_path):
    print("🔍 Image se text parh raha hoon...")
    processed = preprocess_image(image_path)
    reader = easyocr.Reader(['en'])
    results = reader.readtext(processed)
    
    extracted_text = []
    for (bbox, text, confidence) in results:
        if confidence > 0.3:
            extracted_text.append(text.lower().strip())
    
    return extracted_text

# ─────────────────────────────────────────
# Step 3: RxNorm se check karo — medicine hai ya nahi
# ─────────────────────────────────────────
def is_medicine(word):
    """RxNorm se dynamically check karo"""
    if len(word) < 4:
        return False
    
    url = f"https://rxnav.nlm.nih.gov/REST/rxcui.json?name={word}"
    try:
        response = requests.get(url, timeout=3)
        data = response.json()
        rxcui = data['idGroup'].get('rxnormId')
        return rxcui is not None
    except:
        return False

# ─────────────────────────────────────────
# Step 4: Text mein se medicines dhundho
# ─────────────────────────────────────────
def find_medicines(extracted_text):
    found_medicines = []
    full_text = ' '.join(extracted_text)
    print(f"\n🔍 Full text: {full_text}")
    
    print("\n🔍 RxNorm se medicines verify ho rahi hain...")
    
    for word in extracted_text:
        # Clean karo
        clean_word = ''.join(filter(str.isalpha, word)).lower()
        
        if len(clean_word) < 4:
            continue
        
        # RxNorm se check karo — ID milti hai?
        from drug_checker import get_rxcui
        rxcui = get_rxcui(clean_word)
        
        if rxcui:  # ID mili = medicine hai!
            if clean_word not in found_medicines:
                found_medicines.append(clean_word)
                print(f"✅ Medicine mili: {clean_word} (ID: {rxcui})")
    
    return found_medicines

# ─────────────────────────────────────────
# Step 5: Interaction Check Karo
# ─────────────────────────────────────────
def scan_prescription(image_path):
    print(f"\n📸 Prescription scan ho rahi hai: {image_path}")
    print("─" * 40)
    
    # Text nikalo
    extracted_text = extract_text(image_path)
    print(f"\n📝 Image se text mila:\n{' | '.join(extracted_text)}")
    
    # Medicines dhundho
    medicines = find_medicines(extracted_text)
    
    if not medicines:
        print("\n❌ Koi medicine nahi mili image mein!")
        return
    
    print(f"\n💊 Medicines mili: {medicines}")
    
    # Interaction check karo
    if len(medicines) >= 2:
        print(f"\n🔍 Interaction check ho raha hai...")
        print("─" * 40)
        
        for i in range(len(medicines)):
            for j in range(i+1, len(medicines)):
                result = check_interaction(medicines[i], medicines[j])
                
                if result.get('interactions_found'):
                    print(f"⚠️  INTERACTION MILI!")
                    print(f"💊 {medicines[i]} + {medicines[j]}")
                    print(f"🔴 {result['message']}")
                else:
                    print(f"✅ {medicines[i]} + {medicines[j]} — Safe hai!")
                print("─" * 40)
    else:
        print(f"\n✅ Sirf ek medicine mili — interaction check ki zaroorat nahi!")

# ─────────────────────────────────────────
# Test
# ─────────────────────────────────────────
if __name__ == "__main__":
    image_path = input("Prescription image ka path do: ")
    scan_prescription(image_path)