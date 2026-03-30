from PIL import Image, ImageDraw, ImageFont

img = Image.new('RGB', (600, 300), color='white')
draw = ImageDraw.Draw(img)

# Bada font use karo
try:
    font = ImageFont.truetype("arial.ttf", 30)
except:
    font = ImageFont.load_default()

draw.text((50, 30),  "PRESCRIPTION",      fill='black', font=font)
draw.text((50, 80),  "Patient: Ali Khan",  fill='black', font=font)
draw.text((50, 130), "1. Aspirin 81mg",    fill='black', font=font)
draw.text((50, 180), "2. Warfarin 5mg",    fill='black', font=font)
draw.text((50, 230), "Dr. Ahmed Khan",     fill='black', font=font)

img.save("test_prescription.png")
print("✅ Better image ban gayi!")