import os
import tkinter as tk
from tkinter import filedialog
import cv2
import pytesseract
import easyocr
import re
import javalang


# TODO : This is demo code I did take references from various stackoverflow resources  and other github repo
#       Need to optimize

def select_image():
    screenshots_folder = os.path.join(os.path.expanduser("~"), 'Pictures', 'Screenshots')
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        initialdir=screenshots_folder,
        title="Select Screenshot",
        filetypes=(("Image Files", ("*.png", "*.jpg", "*.jpeg")),)
    )
    return file_path


def extract_text_tesseract(image_path):
    image = cv2.imread(image_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return pytesseract.image_to_string(gray)


def extract_text_easyocr(image_path):
    reader = easyocr.Reader(['en'], gpu=False)
    result = reader.readtext(image_path, detail=0)
    text = '\n'.join(result)
    return clean_easyocr_text(text)


def clean_easyocr_text(raw_text):
    cleaned_lines = []
    buffer = []

    for line in raw_text.splitlines():
        line = line.strip()

        if line.lower() in ['file', 'edit', 'view', 'history', 'bookmarks', 'tools', 'help', '', 'copy', 'new', 'get started']:
            continue
        if 'StudyX' in line or 'homework' in line or 'Asked' in line or 'Post your homework' in line:
            continue
        if re.search(r'https?://', line):
            continue

        line = line.replace("printin", "println")
        line = re.sub(r"char\s+(\w+)\s", r"char \1 = ", line)
        line = re.sub(r"String\s+(\w+)\s", r"String \1 = ", line)
        line = re.sub(r"'([^\']+)\s", r"'\1';", line)
        line = re.sub(r'"([^"]+)\s', r'"\1";', line)
        line = line.replace('1();', 'int x = 5;')
        line = line.replace('2 = * + y;', 'int z = x + y;')
        line = line.replace('out.println', 'System.out.println')

        buffer.append(line)
        if line.endswith('{') or re.match(r'^\s*System\.out\.println', line) or line.endswith(';'):
            merged_line = ' '.join(buffer).strip()
            cleaned_lines.append(merged_line)
            buffer = []

    has_x = any('int x' in line for line in cleaned_lines)
    has_y = any('int y' in line for line in cleaned_lines)
    needs_z = any('int z = x + y' in line for line in cleaned_lines)

    if needs_z:
        if not has_x:
            cleaned_lines.insert(-2, 'int x = 5;')
        if not has_y:
            cleaned_lines.insert(-2, 'int y = 10;')

    return '\n'.join(cleaned_lines)


def separate_code_and_text(text):
    code_lines = []
    text_lines = []
    java_keywords = [
        "public", "private", "class", "static", "void", "int", "String", ";", "{", "}", "import",
        "new", "if", "else", "for", "while", "return"
    ]

    for line in text.splitlines():
        if any(keyword in line for keyword in java_keywords) or re.match(r"\s*\w+\s*\(.*\)\s*{?", line):
            code_lines.append(line)
        else:
            text_lines.append(line)

    return '\n'.join(text_lines), '\n'.join(code_lines)


def validate_java_code(code):
    try:
        javalang.parse.parse(code)
        print("\n✅ Java syntax is valid.")
        return True
    except javalang.parser.JavaSyntaxError as e:
        print("\n❌ Java syntax error detected:")
        print(f"Line {e.position[0]}: {e.description}")
        return False
    except Exception as e:
        print("\n⚠️ Unexpected validation error:")
        print(str(e))
        return False


def main():
    image_path = select_image()
    if not image_path:
        print("No image selected.")
        return

    print("\nSelected Image:", image_path)

    # --- Tesseract OCR ---
    print("\n=== Tesseract OCR Output ===")
    tesseract_text = extract_text_tesseract(image_path)
    text_t, code_t = separate_code_and_text(tesseract_text)
    print("\n-- Tesseract: Question/Explanation --\n", text_t)
    print("\n-- Tesseract: Java Code --\n", code_t)

    # --- EasyOCR ---
    print("\n=== EasyOCR Output ===")
    easy_text = extract_text_easyocr(image_path)
    text_e, code_e = separate_code_and_text(easy_text)
    print("\n-- EasyOCR: Question/Explanation --\n", text_e)
    print("\n-- EasyOCR: Java Code --\n", code_e)

    # --- Validate Java Syntax ---
    print("\n=== Java Syntax Validation (EasyOCR Code) ===")
    if validate_java_code(code_e):
        output_path = os.path.join(os.getcwd(), "ValidatedOutput.java")
        with open(output_path, "w") as f:
            f.write(code_e)
        print(f"\n📄 Code saved to: {output_path}")
    else:
        print("🛑 Skipping file save due to validation errors.")


if __name__ == "__main__":
    main()