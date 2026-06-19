import pdfplumber
import re


def parse_resume(file_bytes: bytes) -> str:
    text_parts = []
    with pdfplumber.open(file_bytes) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text(x_tolerance=2, y_tolerance=2)
            if page_text:
                text_parts.append(page_text)

    raw = "\n".join(text_parts)
    cleaned = re.sub(r'\n{3,}', '\n\n', raw)
    cleaned = re.sub(r'[ \t]+', ' ', cleaned)
    return cleaned.strip()
