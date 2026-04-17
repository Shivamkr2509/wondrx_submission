"""Utility functions."""

from typing import List, Dict
import json

class EvaluationUtils:
    """Utilities."""
    
    @staticmethod
    def compare_extractions(manual: Dict, extracted: Dict, fields: List[str]) -> Dict:
        """Compare extractions."""
        matches = {}
        for field in fields:
            manual_val = manual.get(field)
            extracted_val = extracted.get(field)
            matches[field] = manual_val == extracted_val
        
        return matches
    
    @staticmethod
    def analyze_extraction_quality(results: List[Dict]) -> Dict:
        """Analyze extraction quality."""
        stats = {
            'total_records': len(results),
            'field_stats': {
                'medicine_name': {'extracted': 0, 'null': 0},
                'form': {'extracted': 0, 'null': 0},
                'strength': {'extracted': 0, 'null': 0},
                'dosage': {'extracted': 0, 'null': 0},
                'frequency': {'extracted': 0, 'null': 0},
                'duration': {'extracted': 0, 'null': 0},
                'notes': {'extracted': 0, 'null': 0},
            }
        }
        
        for result in results:
            for field in stats['field_stats'].keys():
                if result.get(field):
                    stats['field_stats'][field]['extracted'] += 1
                else:
                    stats['field_stats'][field]['null'] += 1
        
        return stats
    

