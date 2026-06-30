from typing import Dict, Any

def _get_value_by_path(data: Dict, path: str) -> Any:
    """
    Simple path extractor to handle keys like 'emails[0]' or 'skills[].name'.
    Returns None if the path doesn't exist or is invalid.
    """
    if not path:
        return None
    
    # Handle the specific array-object mapping for skills requested in the prompt
    if path == "skills[].name":
        return [skill.get("name") for skill in data.get("skills", [])]
    
    # Handle simple array indexing like 'emails[0]'
    if "[" in path and "]" in path and not path.endswith("[]"):
        try:
            key, index_str = path.split("[", 1)
            index = int(index_str.replace("]", ""))
            arr = data.get(key, [])
            if arr and len(arr) > index:
                return arr[index]
        except (ValueError, IndexError):
            return None
        return None
        
    # Default top-level key fallback
    return data.get(path)

def apply_projection(canonical_record: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    """Applies the runtime config to reshape the canonical record."""
    projected_record = {}
    
    on_missing = config.get("on_missing", "null")
    include_confidence = config.get("include_confidence", True)
    
    for field_def in config.get("fields", []):
        out_path = field_def.get("path")
        # Default to out_path if 'from' is missing
        in_path = field_def.get("from", out_path) 
        
        val = _get_value_by_path(canonical_record, in_path)
        
        # Handle Missing Values Policy
        if val is None or (isinstance(val, list) and len(val) == 0):
            if field_def.get("required") and on_missing == "error":
                raise ValueError(f"Validation Error: Required field missing -> {out_path}")
            elif on_missing == "omit":
                continue
            else:
                projected_record[out_path] = None
        else:
            projected_record[out_path] = val
            
    # Handle Provenance & Confidence Toggling
    if include_confidence:
        if "overall_confidence" in canonical_record:
            projected_record["overall_confidence"] = canonical_record["overall_confidence"]
        if "provenance" in canonical_record:
            projected_record["provenance"] = canonical_record["provenance"]
        
    return projected_record