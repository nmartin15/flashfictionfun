"""
Word choice optimization utilities for stronger, more concrete language.
"""
import re
from typing import List, Dict
from .text_utils import clean_whitespace

# Word replacement dictionaries for stronger alternatives
WEAK_WORD_REPLACEMENTS: Dict[str, List[str]] = {
    "good": ["excellent", "remarkable", "striking", "compelling", "vivid"],
    "bad": ["terrible", "devastating", "harsh", "brutal", "cruel"],
    "big": ["massive", "towering", "immense", "vast", "colossal"],
    "small": ["tiny", "minute", "minuscule", "microscopic", "fragile"],
    "walk": ["stroll", "trudge", "march", "wander", "stagger"],
    "run": ["sprint", "dash", "flee", "bolt", "race"],
    "look": ["gaze", "stare", "peer", "glance", "examine"],
    "say": ["whisper", "mutter", "declare", "announce", "murmur"],
    "think": ["contemplate", "ponder", "consider", "reflect", "wonder"],
    "feel": ["sense", "perceive", "experience", "detect", "notice"],
    "get": ["obtain", "acquire", "retrieve", "secure", "attain"],
    "make": ["create", "craft", "forge", "construct", "build"],
    "very": [],  # Remove intensifiers, use stronger base words
    "really": [],
    "quite": [],
    "pretty": [],
    "just": [],
    "only": [],
    "actually": [],
    "basically": [],
}

# Filler words/phrases to remove
FILLER_PATTERNS = [
    r'\b(you know|I mean|like|um|uh|er|ah)\b',
    r'\b(kind of|sort of|a bit|a little)\b',
    r'\b(in order to|so as to)\b',  # Replace with "to"
    r'\b(due to the fact that)\b',  # Replace with "because"
    r'\b(at this point in time)\b',  # Replace with "now"
    r'\b(for the purpose of)\b',  # Replace with "for"
]

# Weak phrases to strengthen
WEAK_PHRASES = {
    "a lot of": "many",
    "a number of": "several",
    "in the event that": "if",
    "in case of": "if",
    "with regard to": "about",
    "in relation to": "about",
    "in the process of": "while",
}


def strengthen_word(word: str, context: str = "") -> str:
    """
    Replace weak words with stronger alternatives.
    
    Args:
        word: The word to potentially strengthen
        context: Optional context for better replacement selection
        
    Returns:
        Strengthened word or original if no replacement found
    """
    word_lower = word.lower()
    
    if word_lower in WEAK_WORD_REPLACEMENTS:
        replacements = WEAK_WORD_REPLACEMENTS[word_lower]
        if replacements:
            # For now, return first alternative (could be enhanced with context-aware selection)
            return replacements[0]
    
    return word


def remove_fillers(text: str) -> str:
    """
    Remove filler words and phrases from text.
    
    Args:
        text: Text to clean
        
    Returns:
        Text with fillers removed
    """
    cleaned = text
    for pattern in FILLER_PATTERNS:
        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
    
    # Replace weak phrases
    for weak, strong in WEAK_PHRASES.items():
        cleaned = re.sub(r'\b' + re.escape(weak) + r'\b', strong, cleaned, flags=re.IGNORECASE)
    
    # Clean up extra spaces
    return clean_whitespace(cleaned)


def strengthen_verbs(text: str) -> str:
    """
    Identify and strengthen weak verbs in text.
    
    Args:
        text: Text to strengthen
        
    Returns:
        Text with stronger verbs
    """
    words = text.split()
    strengthened = []
    
    for word in words:
        # Remove punctuation for checking
        word_clean = re.sub(r'[^\w]', '', word.lower())
        if word_clean in WEAK_WORD_REPLACEMENTS:
            replacement = strengthen_word(word_clean)
            # Preserve original capitalization and punctuation
            if word[0].isupper():
                replacement = replacement.capitalize()
            # Preserve trailing punctuation
            if not word[-1].isalnum():
                replacement += word[-1]
            strengthened.append(replacement)
        else:
            strengthened.append(word)
    
    return ' '.join(strengthened)


def optimize_word_choice(text: str) -> str:
    """
    Comprehensive word choice optimization.
    
    Args:
        text: Text to optimize
        
    Returns:
        Text with optimized word choices
    """
    # Remove fillers first
    text = remove_fillers(text)
    
    # Strengthen verbs and weak words
    text = strengthen_verbs(text)
    
    # Clean up any double spaces
    return clean_whitespace(text)

