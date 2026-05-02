import json
import os
import re
from pathlib import Path

import nltk
import PyPDF2

from config import CHUNKS_JSON_PATH, PDF_PATH

# SECTION MAPPING
SECTION_MAPPING = {
    "SECTION 1": "Introduction",
    "SECTION 2": "General Policies",
    "SECTION 3": "Employment Information",
    "SECTION 4": "Compensation",
    "SECTION 5": "Health and Safety",
    "SECTION 6": "Hiring",
    "SECTION 7": "Problem Resolution",
    "SECTION 8": "Change of Status",
    "APPENDIX A": "Legislation"
}

# POLICY TITLES (Auto-detected)
POLICY_TITLES = [
    # SECTION 1
    "Objectives of the Template",
    "Objectives of the Human Resource Policy",
    "Eligibility and Scope",
    "Implementation and Monitoring",
    "File Management and Amendments",

    # SECTION 2
    "Decent Work",
    "Code of Ethics",
    "Harassment-free Workplace",
    "Confidentiality",
    "Conflict of Interest",
    "Reporting Violations",

    # SECTION 3
    "Hours of Work",
    "Dress Code",
    "Overtime/Lieu Time",
    "Travel and Expense Claims",
    "Statutory Holidays",
    "Personnel Confidentiality",
    "Outside Employment",
    "Participation in Community Activities",
    "Solicitation on Foundation property",
    "Personal Use of Foundation Equipment",
    "Accuracy of Record",
    "Technology – Computer Use, Business Phones, Internet and Email",
    "Cell Phone Usage",
    "Insurance for Employee or Volunteer Use of Own Auto",
    "Contact with media",

    # SECTION 4
    "Salaries, Wages & Benefits",
    "Vacation",
    "Professional Development",
    "Leave of Absence",
    "Sick Leave",
    "Time Off For Medical Appointments",

    # SECTION 5
    "Health and Safety",
    "Fitness for Duty",

    # SECTION 6
    "Hiring Process",
    "Recruitment",
    "Selection",
    "Written Offer of Employment",
    "Orientation",
    "Probationary Review",
    "Performance Appraisals",

    # SECTION 7
    "Progressive Discipline",
    "Complaint and Anti-Harassment Policy",

    # SECTION 8
    "Resignation & Termination",
    "Issuing References"
]

# CLEANING

def clean_text(t):
    """Fix PDF broken text, join lines, remove garbage."""
    if not t:
        return ""

    t = t.replace("\x0c", " ")
    t = t.replace("­", "")

    # Fix hyphenated line breaks
    t = re.sub(r"(\w+)-\s*\n\s*(\w+)", r"\1\2", t)

    # Join lines that are not paragraph breaks
    t = re.sub(r"\n(?=\w)", " ", t)

    t = re.sub(r"\s+", " ", t)
    return t.strip()


# DETECT SECTION 

def detect_section(text):
    for key in SECTION_MAPPING:
        if key in text:
            return key, SECTION_MAPPING[key]
    return None, None

# DETECT POLICY TITLE

def detect_policy_title(text):
    for title in POLICY_TITLES:
        if title.lower() in text.lower():
            return title
    return None


# HYBRID CHUNKING

def hybrid_chunk(text, max_words=180, overlap=40):
    """Split by sentences, then ensure chunks are approx 150–250 words."""
    sentences = nltk.sent_tokenize(text)
    chunks = []
    current = []

    word_count = 0

    for sent in sentences:
        s_words = sent.split()

        # If adding this sentence exceeds max words → finalize current chunk
        if word_count + len(s_words) > max_words:
            chunks.append(" ".join(current).strip())
            current = current[-overlap:]  # overlapping buffer
            word_count = len(current)

        current.append(sent)
        word_count += len(s_words)

    if current:
        chunks.append(" ".join(current).strip())

    return chunks


# process PDF

def process_pdf(pdf_path):
    if not os.path.exists(pdf_path):
        raise FileNotFoundError("PDF not found: " + pdf_path)

    reader = PyPDF2.PdfReader(open(pdf_path, "rb"))
    pages = []

    for i, page in enumerate(reader.pages, 1):
        raw = page.extract_text() or ""
        cleaned = clean_text(raw)
        pages.append({"page": i, "text": cleaned})

    return pages


# BUILD CHUNKS

def build_chunks(pages):
    chunks = []
    chunk_id = 1

    current_section = None
    current_section_name = None
    current_title = None
    buffer = ""

    for p in pages:
        text = p["text"]
        page_number = p["page"]

        # Detect section
        sec_num, sec_name = detect_section(text)
        if sec_num:
            current_section = sec_num
            current_section_name = sec_name

        # Detect policy title
        title = detect_policy_title(text)
        if title:
            # Flush previous buffer as its own chunks
            if buffer.strip():
                for c in hybrid_chunk(buffer):
                    chunks.append({
                        "chunk_id": chunk_id,
                        "section_number": current_section,
                        "section_name": current_section_name,
                        "policy_title": current_title,
                        "content": c,
                        "page_number": page_number,
                        "token_count": len(c.split())
                    })
                    chunk_id += 1

            buffer = ""  # reset
            current_title = title

        buffer += " " + text

    # Final flush
    if buffer.strip():
        for c in hybrid_chunk(buffer):
            chunks.append({
                "chunk_id": chunk_id,
                "section_number": current_section,
                "section_name": current_section_name,
                "policy_title": current_title,
                "content": c,
                "page_number": pages[-1]["page"],
                "token_count": len(c.split())
            })
            chunk_id += 1

    return chunks
# SAVE JSON

def save_json(chunks, output=None):
    if output is None:
        output = str(CHUNKS_JSON_PATH)
    data = {
        "document_name": Path(PDF_PATH).name,
        "total_chunks": len(chunks),
        "chunks": chunks,
    }
    json.dump(data, open(output, "w", encoding="utf-8"), indent=2)
    print("✓ Saved:", output)
# MAIN FUNCTION

def main():
    nltk.download("punkt_tab", quiet=True)

    pdf_path = str(PDF_PATH)
    print("Extracting PDF...")
    pages = process_pdf(pdf_path)
    chunks = build_chunks(pages)
    save_json(chunks)
    print(f"Total chunks: {len(chunks)}")
    print("Done.")
if __name__ == "__main__":
    main()
