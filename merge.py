from typing import List, Dict, Any

def merge_profiles(candidate_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Merges multiple source records into one canonical profile.
    Resolves conflicts by choosing the value with the highest confidence.
    """
    if not candidate_records:
        return {}

    canonical_profile = {
        "full_name": None,
        "emails": [],
        "phones": [],
        "skills": [],
        "provenance": []
    }
    
    # Track the highest confidence score seen for single-value fields
    best_scores = {
        "full_name": 0.0,
    }

    total_confidence = 0
    field_count = 0

    for record in candidate_records:
        source = record.get("source_type")
        score = record.get("confidence_score", 0.5)

        # 1. Merge Single Value Fields (Highest confidence wins)
        if record.get("full_name") and score > best_scores["full_name"]:
            canonical_profile["full_name"] = record["full_name"]
            best_scores["full_name"] = score
            _add_provenance(canonical_profile, "full_name", source, "confidence_winner")
            total_confidence += score
            field_count += 1

        # 2. Merge Array Fields (Deduplicate and append)
        for email in record.get("emails", []):
            if email not in canonical_profile["emails"]:
                canonical_profile["emails"].append(email)
                _add_provenance(canonical_profile, f"emails[{len(canonical_profile['emails'])-1}]", source, "append_unique")

        for phone in record.get("phones", []):
            if phone not in canonical_profile["phones"]:
                canonical_profile["phones"].append(phone)
                _add_provenance(canonical_profile, f"phones[{len(canonical_profile['phones'])-1}]", source, "append_unique")

        for skill in record.get("skills", []):
            # Checking uniqueness by skill name
            existing_skills = [s.get("name") for s in canonical_profile["skills"]]
            if skill.get("name") not in existing_skills:
                skill_entry = {
                    "name": skill.get("name"), 
                    "confidence": score, 
                    "sources": [source]
                }
                canonical_profile["skills"].append(skill_entry)

    # Calculate overall confidence average
    canonical_profile["overall_confidence"] = round(total_confidence / field_count, 2) if field_count > 0 else 0

    return canonical_profile

def _add_provenance(profile: Dict, field: str, source: str, method: str):
    """Helper to track where data came from."""
    profile["provenance"].append({
        "field": field,
        "source": source,
        "method": method
    })