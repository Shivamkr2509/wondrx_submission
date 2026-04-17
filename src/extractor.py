"""Prescription field extraction."""

import re
from typing import Optional, List, Tuple, Dict
from patterns import PrescriptionPatterns
from preprocess import TextPreprocessor

class PrescriptionExtractor:
    """Extracts fields from prescription text."""
    
    def __init__(self):
        self.patterns = PrescriptionPatterns()
        self.compiled_patterns = PrescriptionPatterns.compile_patterns()
    
    def extract_strength(self, text: str) -> Optional[str]:
        """Extract strength."""
        for pattern in self.compiled_patterns['strength']:
            match = pattern.search(text)
            if match:
                matched_text = match.group(0).strip()
                # Normalize spacing in matched text
                matched_text = re.sub(r'\s+', ' ', matched_text)
                return matched_text
        
        return None
    
    def extract_form(self, text: str) -> Optional[str]:
        """Extract form."""
        text_lower = text.lower()
        
        for form_type, keywords in self.patterns.FORM_KEYWORDS.items():
            for keyword in keywords:
                if re.search(r'\b' + keyword + r'\b', text_lower):
                    return form_type
        
        return None
    
    def extract_dosage(self, text: str) -> Optional[str]:
        """Extract dosage."""
        # Look for ratio patterns first (1-0-1, 0-0-1-1)
        ratio_match = re.search(r'\b(\d+(?:[-\s]\d+){2,})\b', text)
        if ratio_match:
            # Verify it's actually a dose ratio (small numbers, usually <= 4 parts)
            ratio_parts = re.findall(r'\d+', ratio_match.group(1))
            if len(ratio_parts) >= 3 and all(int(p) <= 9 for p in ratio_parts):  # Small numbers indicate ratios
                return ratio_match.group(1).replace(' ', '-')
        
        # Look for standard dosage patterns
        for pattern in self.compiled_patterns['dosage']:
            match = pattern.search(text)
            if match:
                matched_text = match.group(0).strip()
                # Clean up the match
                matched_text = re.sub(r'\s+', ' ', matched_text)
                
                # Make sure it's not just a number without context
                if not re.match(r'^\d+$', matched_text):
                    return matched_text
        
        return None
    
    def extract_frequency(self, text: str) -> Optional[str]:
        """Extract frequency."""
        text_lower = text.lower()
        
        standard_freqs = ['od', 'bd', 'tds', 'qid', 'sos', 'hs']
        for freq in standard_freqs:
            if re.search(r'\b' + freq + r'\b', text_lower):
                return freq.upper()
        
        natural_patterns = [
            (r'\bonce\s+daily\b', 'OD'),
            (r'\btwice\s+daily\b', 'BD'),
            (r'\bthrice\s+daily\b', 'TDS'),
            (r'\bfour\s+times\s+daily\b', 'QID'),
            (r'\bevery\s+(\d+)\s+hours?\b', 'hours'),
            (r'\bq\s*(\d+)\s*h\b', 'hours'),
        ]
        
        for pattern, replacement in natural_patterns:
            match = re.search(pattern, text_lower)
            if match:
                if replacement == 'hours':
                    hours = match.group(1)
                    if hours == '8':
                        return 'TDS'
                    else:
                        return f'Every {hours}H'
                else:
                    return replacement
        
        if 'morning' in text_lower and 'evening' in text_lower:
            return 'BD'
        elif 'morning' in text_lower and 'bedtime' not in text_lower:
            return 'OD'
        elif 'bedtime' in text_lower:
            return 'HS'
        
        return None
    
    def extract_duration(self, text: str) -> Optional[str]:
        """Extract duration."""
        text_lower = text.lower()
        
        # Priority: look for "x" patterns first (x7d, x2wk)
        x_pattern_match = re.search(r'\bx\s*(\d+)\s*([dwm]|days?|weeks?|months?)?', text_lower)
        if x_pattern_match:
            num = x_pattern_match.group(1)
            unit = x_pattern_match.group(2) or 'days'
            
            if unit in ['d', 'days', 'day']:
                return f'{num} days'
            elif unit in ['w', 'wk', 'weeks', 'week']:
                return f'{num} weeks'
            elif unit in ['m', 'months', 'month']:
                return f'{num} months'
        
        # Standard patterns: "5 days", "10d", "2 weeks", "1wk"
        for pattern in self.compiled_patterns['duration']:
            match = pattern.search(text_lower)
            if match:
                num = match.group(1)
                matched_full = match.group(0).strip()
                
                # Determine unit from the match
                if any(c in matched_full.lower() for c in ['d']):
                    if 'wk' in matched_full.lower() or 'w' in matched_full.lower():
                        return f'{num} weeks'
                    else:
                        return f'{num} days'
                elif any(c in matched_full.lower() for c in ['w', 'wk']):
                    return f'{num} weeks'
                elif any(c in matched_full.lower() for c in ['m']):
                    if 'month' in matched_full.lower():
                        return f'{num} months'
                    # else it's likely "mg" or similar, skip
                    continue
        
        return None
    
    def extract_medicine_name(self, text: str, exclude_parts: List[str]) -> Optional[str]:
        """Extract medicine name."""
        # Remove form indicators from beginning
        processed = re.sub(r'^(tab\.?|cap\.?|t/)\s+', '', text.lower(), flags=re.IGNORECASE)
        
        # Remove all extracted parts (after removing them from text)
        temp_text = processed
        for part in exclude_parts:
            if part:
                temp_text = temp_text.replace(part.lower(), '')
        
        # Split into words and filter
        words = temp_text.split()
        medicine_words = []
        
        for word in words:
            # Stop when we hit a number or keyword
            if any(c.isdigit() for c in word):
                break
            
            # Skip skip words and context words
            if word.lower() in self.patterns.SKIP_WORDS:
                break
            
            if word.lower() in self.patterns.CONTEXT_KEYWORDS:
                break
            
            # Skip pure numbers
            if word.isdigit():
                continue
            
            # Skip very short fragments (likely typos or separators)
            if len(word) < 2 and not word.isalpha():
                continue
            
            medicine_words.append(word)
        
        # Join and title case
        if medicine_words:
            name = ' '.join(medicine_words).title()
            # Handle special cases and abbreviations
            name = self._normalize_medicine_name(name)
            return name if len(name) > 1 else None
        
        return None
    
    def _normalize_medicine_name(self, name: str) -> str:
        """Normalize medicine name."""
        # Remove trailing articles or prepositions
        name = re.sub(r'\b(for|and|or|with|empty|stomach|food|milk|water)\s*$', '', name, flags=re.IGNORECASE).strip()
        
        # Remove trailing junk
        name = re.sub(r'\s*[,;:/\-]+\s*$', '', name).strip()
        
        return name
    
    def extract_notes(self, text: str, extracted_fields: Dict) -> Optional[str]:
        """Extract notes."""
        # Start with full text
        notes_text = text.lower()
        
        # Remove all extracted parts
        for field, value in extracted_fields.items():
            if value:
                notes_text = notes_text.replace(value.lower(), '')
        
        # Remove form indicators
        for form_type, keywords in self.patterns.FORM_KEYWORDS.items():
            for keyword in keywords:
                notes_text = re.sub(r'\b' + keyword + r'\b', '', notes_text, flags=re.IGNORECASE)
        
        # Remove medicine name
        if extracted_fields.get('medicine_name'):
            notes_text = notes_text.replace(extracted_fields['medicine_name'].lower(), '')
        
        # Clean up special characters and separators aggressively
        notes_text = re.sub(r'[/x,;:.\-]+', ' ', notes_text)
        notes_text = re.sub(r'\s+', ' ', notes_text)
        
        # Split and filter fragments
        words = notes_text.split()
        valid_words = []
        
        junk_words = {'', 'a', 'an', 'the', 'of', 'in', 'at', 'for', 's', 'x', 'each', 'per', 'ml', 'mg', 'g', 'mcg'}
        
        for word in words:
            word = word.strip()
            
            # Skip empty
            if not word:
                continue
            
            # Skip junk words
            if word in junk_words:
                continue
            
            # Skip single characters
            if len(word) == 1:
                continue
            
            # Skip pure numbers
            if word.isdigit():
                continue
            
            valid_words.append(word)
        
        # Join and clean
        notes = ' '.join(valid_words).strip()
        
        # Remove any remaining multiple spaces
        notes = re.sub(r'\s+', ' ', notes).strip()
        
        return notes if notes else None
    
    def extract(self, raw_text: str) -> Dict:
        """Extract all fields."""
        # Preprocess text
        _, processed_text = TextPreprocessor.get_original_and_processed(raw_text)
        
        # Extract fields in order of confidence/priority
        strength = self.extract_strength(processed_text)
        form = self.extract_form(processed_text)
        frequency = self.extract_frequency(processed_text)
        duration = self.extract_duration(processed_text)
        dosage = self.extract_dosage(processed_text)
        
        # Extract medicine name (excluding already extracted parts)
        medicine_name = self.extract_medicine_name(
            processed_text,
            [medicine_name for medicine_name in [strength, form, frequency, duration, dosage] if medicine_name]
        )
        
        # Extract notes (residual text)
        extracted = {
            'strength': strength,
            'form': form,
            'frequency': frequency,
            'duration': duration,
            'dosage': dosage,
            'medicine_name': medicine_name,
        }
        notes = self.extract_notes(processed_text, extracted)
        
        return {
            'raw_text': raw_text,
            'medicine_name': medicine_name,
            'form': form,
            'strength': strength,
            'dosage': dosage,
            'frequency': frequency,
            'duration': duration,
            'notes': notes,
        }
