"""Prescription extraction pipeline."""

import json
import sys
from pathlib import Path

from extractor import PrescriptionExtractor

def load_prescriptions(input_path: str):
    """Load prescription data from JSON file."""
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        sys.exit(1)
    except json.JSONDecodeError:
        sys.exit(1)

def extract_all_prescriptions(data: list, extractor: PrescriptionExtractor) -> list:
    """
    Extract structured fields from all prescriptions.
    """
    results = []
    
    for item in data:
        raw_text = item['raw_text']
        result = extractor.extract(raw_text)
        results.append(result)
    
    return results

def main():
    """Main pipeline execution."""
    # Setup paths
    input_file = "data/prescription_raw_text_only.json"
    output_file = "output/output.json"
    
    # Ensure output directory exists
    Path("output").mkdir(exist_ok=True)
    
    # Load data
    data = load_prescriptions(input_file)
    
    # Initialize extractor
    extractor = PrescriptionExtractor()
    
    # Extract all prescriptions
    results = extract_all_prescriptions(data, extractor)
    
    # Save results
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    return results

if __name__ == "__main__":
    main()