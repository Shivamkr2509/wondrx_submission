"""Text preprocessing."""

import re
from typing import Tuple

class TextPreprocessor:
    """Text preprocessing."""
    
    # Common typos and their corrections
    TYPO_CORRECTIONS = {
        r'\bfod\b': 'food',
        r'\bfoof\b': 'food',
        r'\bfo\b': 'food',
        r'\bcp\b': 'capsule',
        r'\btb\b': 'tablet',
        r'\bt/\b': 'tab',
        r'\bts\b': 'tablets',
        r'\bdiarrhoa\b': 'diarrhoea',
        r'\bdiarreia\b': 'diarrhoea',
    }
    
    # Abbreviation expansions for better pattern matching
    ABBREVIATION_EXPANSIONS = {
        r'\bod\b': 'once daily',
        r'\bbd\b': 'twice daily',
        r'\btds\b': 'thrice daily',
        r'\bqid\b': 'four times daily',
        r'\bsos\b': 'as needed',
        r'\bhs\b': 'at bedtime',
    }
    
    # Spacing normalization patterns
    SPACING_PATTERNS = [
        (r'(\d)([a-zA-Z])', r'\1 \2'),  # "25mg" -> "25 mg"
        (r'(\d)([.-])(\d)', r'\1\2 \3'),  # "1-0-1" -> "1- 0- 1" (partial, will refine)
        (r'\.(?=[a-zA-Z])', '. '),  # "Tab.Amitriptyline" -> "Tab. Amitriptyline"
        (r'\s+', ' '),  # Multiple spaces to single space
    ]
    
    @staticmethod
    def normalize_spacing(text: str) -> str:
        """Normalize spacing."""
        # Fix spacing before units (25mg -> 25 mg)
        text = re.sub(r'(\d)([a-zA-Z%])', r'\1 \2', text)
        
        # Fix spacing after periods (Tab.Amitriptyline -> Tab. Amitriptyline)
        text = re.sub(r'\.(?=[a-zA-Z])', '. ', text)
        
        # Normalize compound doses (1-0-1 stays as is, but add space around it where needed)
        # This is tricky - we want to preserve "1-0-1" but ensure spacing around it
        
        # Remove multiple consecutive spaces
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    @staticmethod
    def correct_typos(text: str) -> str:
        """Correct typos."""
        text = text.lower()
        
        for typo_pattern, correction in TextPreprocessor.TYPO_CORRECTIONS.items():
            text = re.sub(typo_pattern, correction, text, flags=re.IGNORECASE)
        
        return text
    
    @staticmethod
    def standardize_dose_separators(text: str) -> str:
        """Standardize dose separators."""
        # Pattern for dose ratios: single digit or small numbers separated by dash/dot
        # E.g., 1-0-1, 0-0-1-1, 2-1-2
        dose_ratio_pattern = r'\b(\d)[\s-](\d)[\s-](\d)(?:[\s-](\d))?\b'
        
        # Replace with normalized format (keep as is, just ensure spacing)
        def format_dose_ratio(match):
            parts = []
            for i in range(1, 5):
                if match.group(i):
                    parts.append(match.group(i))
            return '-'.join(parts)
        
        text = re.sub(dose_ratio_pattern, format_dose_ratio, text)
        
        return text
    
    @staticmethod
    def preprocess(text: str) -> str:
        """Preprocess text."""
        # Step 1: Convert to lowercase
        text = text.lower()
        
        # Step 2: Correct common typos
        text = TextPreprocessor.correct_typos(text)
        
        # Step 3: Normalize spacing (e.g., "25mg" -> "25 mg")
        text = TextPreprocessor.normalize_spacing(text)
        
        # Step 4: Standardize dose separators (1-0-1 format)
        text = TextPreprocessor.standardize_dose_separators(text)
        
        # Step 5: Final space normalization
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    @staticmethod
    def get_original_and_processed(raw_text: str) -> Tuple[str, str]:
        """Get original and processed text."""
        processed = TextPreprocessor.preprocess(raw_text)
        return raw_text, processed
