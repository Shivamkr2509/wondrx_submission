"""Prescription extraction patterns."""

import re
from typing import Pattern, Dict

class PrescriptionPatterns:
    """Regex patterns for field extraction."""
    
    # Strength patterns
    STRENGTH_PATTERNS = [
        r'(\d+(?:\.\d+)?)\s*(?:mg|ml|g|mcg|μg|iu|ih|percent|%)',
        r'(\d+(?:\.\d+)?)\s*(?:mg|ml|g|mcg|μg)\s*/\s*(\d+(?:\.\d+)?)\s*(?:mg|ml)',
    ]
    
    # Dosage patterns
    DOSAGE_PATTERNS = [
        r'(\d+(?:\.\d+)?)\s*(?:tablet|tablets|tab|capsule|capsules|cap|drops?|ml|spoon|spoons)',
        r'(\d+(?:[.-]\d+)*)\s*(?:tablet|tablets|tab|capsule|capsules|cap)?',
    ]
    
    # Frequency patterns
    FREQUENCY_PATTERNS = [
        r'\b(od|bd|tds|qid|sos|hs|four\s*times|thrice|twice|once)\b',
        r'\b(once|twice|thrice|four\s*times)\s+(?:daily|day|a day)',
        r'(?:every|q)\s+(\d+)\s*(?:hours?|h)',
        r'\b(morning|evening|night|bedtime)\s+(?:and\s+)?(morning|evening|night|bedtime)',
    ]
    
    # Duration patterns
    DURATION_PATTERNS = [
        r'(\d+)\s*(?:day|days|d)(?:\s+|$)',
        r'(\d+)\s*(?:week|weeks|wk|w)(?:\s+|$)',
        r'(\d+)\s*(?:month|months|m)(?:\s+|$)',
        r'x\s*(\d+)\s*(?:day|days|d)?',
        r'(\d+)d(?:\s+|$)',
        r'(\d+)wk(?:\s+|$)',
        r'(\d+)w(?:\s+|$)',
    ]
    
    # Form patterns
    FORM_KEYWORDS = {
        'tablet': ['tab', 'tablet', 'tablets', 'tb', 'tabs'],
        'capsule': ['cap', 'capsule', 'capsules', 'caps', 'cp'],
        'syrup': ['syr', 'syrup', 'susp', 'suspension', 'liquid'],
        'injection': ['inj', 'injection', 'iv', 'im', 'sc'],
        'drops': ['drop', 'drops', 'gtt', 'gtts'],
        'powder': ['powder', 'pwd', 'pdr'],
        'cream': ['cream', 'crm'],
        'ointment': ['oint', 'ointment'],
    }
    
    # Skip words for filtering
    SKIP_WORDS = {
        'tab', 'tablet', 'tablets', 'tb', 'tabs',
        'cap', 'capsule', 'capsules', 'caps', 'cp',
        'syr', 'syrup', 'susp', 'suspension',
        'inj', 'injection', 'iv', 'im', 'sc',
        'drop', 'drops', 'gtt', 'gtts',
        'powder', 'pwd', 'pdr',
        'cream', 'crm', 'oint', 'ointment',
        'liquid',
        'mg', 'ml', 'g', 'mcg', 'μg', 'iu', 'ih', 'percent', '%',
        'od', 'bd', 'tds', 'qid', 'sos', 'hs',
        'once', 'twice', 'thrice', 'daily', 'day',
        'morning', 'evening', 'night', 'bedtime',
        'times', 'time', 'hours', 'hour', 'h',
        'day', 'days', 'd', 'week', 'weeks', 'wk', 'w',
        'month', 'months', 'm',
        'for', 'at', 'and', 'or', 'with', 'after', 'before',
        'empty', 'stomach', 'food', 'milk', 'water',
        'noon', 'x', 'each', 'per', 'in',
        'fod', 'foof', 'fo',
        'allergy', 'diarrhoea', 'diarrhea', 'pain', 'wheeze', 'cough',
    }
    
    # Special context words that should be included in notes, not medicine name
    CONTEXT_KEYWORDS = {
        'allergy', 'diarrhoea', 'diarrhea', 'pain', 'wheeze', 'cough',
        'infection', 'fever', 'cold', 'flu', 'asthma', 'blood pressure',
    }
    
    # Prepositions and indicators for notes/instructions section
    NOTE_INDICATORS = [
        'for', 'at', 'after', 'before', 'with', 'empty', 'stomach',
        'at bedtime', 'morning only', 'noon only', 'evening only',
        'with milk', 'with water', 'on empty stomach',
    ]
    
    @classmethod
    def compile_patterns(cls) -> Dict[str, list]:
        """Compile all string patterns into regex Pattern objects."""
        compiled = {}
        compiled['strength'] = [re.compile(p, re.IGNORECASE) for p in cls.STRENGTH_PATTERNS]
        compiled['dosage'] = [re.compile(p, re.IGNORECASE) for p in cls.DOSAGE_PATTERNS]
        compiled['frequency'] = [re.compile(p, re.IGNORECASE) for p in cls.FREQUENCY_PATTERNS]
        compiled['duration'] = [re.compile(p, re.IGNORECASE) for p in cls.DURATION_PATTERNS]
        compiled['form_words'] = [re.compile(r'\b' + word + r'\b', re.IGNORECASE) 
                                   for words in cls.FORM_KEYWORDS.values() for word in words]
        return compiled
