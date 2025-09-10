import cv2
import easyocr
import numpy as np
import javalang
import re

#TODO: Heart of image works with Java code only
#    - Need to implement every lanaguage

def extract_code_text(image_path):
    """
    Extracts raw text from an image using EasyOCR and separates it into
    Java code lines and problem description lines.

    Returns a dict with:
      - 'code_lines': [list of lines identified as Java code]
      - 'problem_lines': [list of lines identified as problem instructions]
      - 'raw_text': full OCR output (string)
    """
    raw_text = ""

    # Load image using OpenCV
    img = cv2.imread(image_path)
    if img is None:
        return {'code_lines': [], 'problem_lines': [], 'raw_text': raw_text}

    # ----- Preprocessing -----
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    kernel = np.array([[0, -1, 0],
                       [-1, 5, -1],
                       [0, -1, 0]])
    sharpened = cv2.filter2D(gray, -1, kernel)
    _, binary = cv2.threshold(sharpened, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # ----- OCR Extraction with EasyOCR -----
    reader = easyocr.Reader(['en'], gpu=False)
    result = reader.readtext(binary, detail=0)
    raw_text = '\n'.join(result)

    # ----- Classify Lines -----
    code_lines = []
    problem_lines = []

    code_keywords = [
        'public', 'private', 'protected', 'class', 'interface', 'static', 'final', 'void',
        'int', 'double', 'boolean', 'String', 'new', 'import', 'package', 'if', 'else',
        'for', 'while', 'switch', 'case', 'break', 'continue', 'System.out', '{', '}', ';'
    ]
    task_keywords = [
        'Given', 'Write', 'Implement', 'Swap', 'Find', 'Calculate', 'Compute',
        'Example', 'Examples', 'Constraints', 'Return', 'Assume', 'Given an',
        'the output', 'given an', 'complete the'
    ]

    cleaned_lines = []
    buffer = []

    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue
        if re.search(r'https?://', line) or any(x in line for x in ['StudyX', 'Post your homework']):
            continue

        # OCR Fixes
        line = line.replace("printin", "println")
        line = re.sub(r"char\\s+(\\w+)\\s", r"char \\1 = ", line)
        line = re.sub(r"String\\s+(\\w+)\\s", r"String \\1 = ", line)
        line = re.sub(r"'(.*?)\\s", r"'\\1';", line)
        line = re.sub(r'"(.*?)\\s', r'"\\1";', line)
        line = re.sub(r'(int|double|boolean|char|String)\\s+(\\w+)\\s*=?\\s*([^;]*)', r'\\1 \\2 = \\3;', line)
        line = line.replace('out.println', 'System.out.println')

        buffer.append(line)
        if line.endswith('{') or re.match(r'^\\s*System\\.out\\.println', line) or line.endswith(';'):
            merged = ' '.join(buffer).strip()
            cleaned_lines.append(merged)
            buffer = []

    seen = set()
    cleaned_lines = [line for line in cleaned_lines if not (line in seen or seen.add(line))]

    for line in cleaned_lines:
        if any(kw in line for kw in code_keywords):
            code_lines.append(line)
        elif any(line.lower().startswith(kw.lower()) or f' {kw.lower()} ' in line.lower() for kw in task_keywords):
            problem_lines.append(line)

    return {
        'code_lines': code_lines,
        'problem_lines': problem_lines,
        'raw_text': raw_text
    }

# ------------handle braces---------------------
def has_balanced_braces(code):
    stack = []
    for char in code:
        if char == '{':
            stack.append(char)
        elif char == '}':
            if not stack:
                return False
            stack.pop()
    return len(stack) == 0

# ------------handle jaava code---------------------
def validate_java_code(code_lines):
    """
    Takes a list of Java code lines, validates using javalang,
    and returns structured result indicating validity.
    """
    code = '\n'.join(code_lines)
    try:
        if not has_balanced_braces(code):
            return {
                'valid': False,
                'message': '⚠️ Unbalanced braces detected — possible syntax error.'
            }
        javalang.parse.parse(code)
        return {
            'valid': True,
            'message': '✅ Java code compiles successfully.'
        }
    except javalang.parser.JavaSyntaxError as e:
        return {
            'valid': False,
            'message': f"❌ Java Syntax Error (Line {e.position[0]}): {e.description}"
        }
    except Exception as e:
        return {
            'valid': False,
            'message': f"⚠️ Unexpected error: {str(e)}"
        }