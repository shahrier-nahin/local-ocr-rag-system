import os
import pytesseract
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

IMAGE_DIR = "data/images"
OUTPUT_DIR = "output/text"

os.makedirs(OUTPUT_DIR, exist_ok=True)

for file in os.listdir(IMAGE_DIR):

    if file.endswith(".jpg") or file.endswith(".png"):

        img_path = os.path.join(IMAGE_DIR, file)
        image = Image.open(img_path)

        text = pytesseract.image_to_string(
            image,
            lang="ben+eng"
        )

        output_file = os.path.join(
            OUTPUT_DIR,
            file.split(".")[0] + ".txt"
        )

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(text)

        print(f"Processed: {file}")

print("OCR DONE")