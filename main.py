import argparse
import json
import sys
from extract import extract_from_csv, extract_from_pdf
from normalize import normalize_phone, canonicalize_skill
from merge import merge_profiles
from project import apply_projection

def main():
    parser = argparse.ArgumentParser(description="Eightfold Candidate Profile Transformer")
    parser.add_argument("--csv", help="Path to recruiter CSV file", required=False)
    parser.add_argument("--pdf", help="Path to resume PDF file", required=False)
    parser.add_argument("--config", help="Path to projection config JSON", required=True)
    
    args = parser.parse_args()
    
    raw_records = []
    
    # 1. Ingest & Extract
    if args.csv:
        raw_records.extend(extract_from_csv(args.csv))
    if args.pdf:
        pdf_data = extract_from_pdf(args.pdf)
        if pdf_data:
            raw_records.append(pdf_data)
            
    if not raw_records:
        print("Error: No data extracted. Provide a valid --csv or --pdf.")
        sys.exit(1)
        
    # 2. Normalize
    for record in raw_records:
        if "phones" in record:
            # Rebuild list keeping only valid E.164 numbers
            record["phones"] = [
                normalize_phone(p) for p in record["phones"] if normalize_phone(p)
            ]
        if "skills" in record:
            for skill in record["skills"]:
                if "name" in skill:
                    skill["name"] = canonicalize_skill(skill["name"])
                
    # 3. Merge
    canonical_profile = merge_profiles(raw_records)
    
    # 4. Project & Validate
    try:
        with open(args.config, 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"Error loading config file: {e}")
        sys.exit(1)
        
    try:
        final_output = apply_projection(canonical_profile, config)
    except ValueError as e:
        print(e)
        sys.exit(1)
        
    # Output to console
    print(json.dumps(final_output, indent=2))

if __name__ == "__main__":
    main()