import csv
import json
import fitz  # PyMuPDF
from typing import List, Dict, Any

def extract_from_csv(file_path: str) -> List[Dict[str, Any]]:
    """Reads a recruiter CSV and maps it to the base schema."""
    extracted_records = []
    try:
        with open(file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Map CSV columns to our internal base schema
                record = {
                    "source_type": "csv",
                    "full_name": row.get("name"),
                    "emails": [row.get("email")] if row.get("email") else [],
                    "phones": [row.get("phone")] if row.get("phone") else [],
                    "location": {"country": None}, # Assuming CSV doesn't have this, or add it if it does
                    "headline": row.get("title"),
                    "skills": [], 
                    "confidence_score": 0.8  # Base confidence for CSV structured data
                }
                extracted_records.append(record)
    except Exception as e:
        print(f"Error reading CSV {file_path}: {e}")
    
    return extracted_records

def extract_from_pdf(file_path: str) -> Dict[str, Any]:
    """Reads a PDF resume and extracts basic structured data lines."""
    text = ""
    try:
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text()
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
        return None

    # Simple rule-based extraction to test without an LLM key
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    extracted = {
        "source_type": "resume_pdf",
        "full_name": lines[0] if lines else "Unknown",
        "emails": [],
        "phones": [],
        "skills": [],
        "confidence_score": 0.9
    }
    
    for line in lines:
        if "Email:" in line:
            extracted["emails"].append(line.split("Email:")[1].strip())
        elif "Phone:" in line:
            extracted["phones"].append(line.split("Phone:")[1].strip())
        elif "Skills:" in line:
            skills_list = line.split("Skills:")[1].split(",")
            extracted["skills"] = [{"name": s.strip()} for s in skills_list]
            
    return extracted