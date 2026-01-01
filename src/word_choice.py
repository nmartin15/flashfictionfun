"""
Word choice optimization utilities for stronger, more concrete language.
"""
import re
from typing import List, Dict, Optional, Tuple
from .text_utils import clean_whitespace

# Try to import spaCy for NLP-based context-aware replacements
try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False

# Lazy-loaded spaCy model
_nlp_model = None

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

# Filler words/phrases to remove (these are removed entirely)
FILLER_PATTERNS = [
    r'\b(you know|I mean|like|um|uh|er|ah)\b',
    r'\b(kind of|sort of|a bit|a little)\b',
]

# Note: Phrases like "in order to" are handled by WEAK_PHRASES (replaced, not removed)

# Weak phrases to strengthen
WEAK_PHRASES = {
    "a lot of": "many",
    "a number of": "several",
    "in order to": "to",
    "so as to": "to",
    "in the event that": "if",
    "in case of": "if",
    "with regard to": "about",
    "in relation to": "about",
    "in the process of": "while",
    "due to the fact that": "because",
    "at this point in time": "now",
    "for the purpose of": "for",
}

# Compile regular expressions outside the function for better performance
COMPILED_FILLER_PATTERNS = [re.compile(pattern, re.IGNORECASE) for pattern in FILLER_PATTERNS]

# Map words to expected POS tags for context-aware replacement
# Only replace words when they match their expected grammatical role
WORD_POS_MAPPING: Dict[str, List[str]] = {
    # Verbs - only replace when word is actually a verb
    "walk": ["VERB"],
    "run": ["VERB"],
    "look": ["VERB"],
    "say": ["VERB"],
    "think": ["VERB"],
    "feel": ["VERB"],
    "get": ["VERB"],
    "make": ["VERB"],
    # Adjectives - only replace when word is an adjective
    "good": ["ADJ"],
    "bad": ["ADJ"],
    "big": ["ADJ"],
    "small": ["ADJ"],
    # Adverbs - only replace when word is an adverb
    "very": ["ADV"],
    "really": ["ADV"],
    "quite": ["ADV"],
    "pretty": ["ADV"],
    "just": ["ADV"],
    "only": ["ADV"],
    "actually": ["ADV"],
    "basically": ["ADV"],
}

# Idiomatic expressions to preserve (don't replace words in these contexts)
IDIOMATIC_PATTERNS = [
    (r'\brun\s+(?:a|an|the)\s+\w+', ['run']),  # "run a business", "run the show"
    (r'\bmake\s+(?:a|an|the)\s+\w+', ['make']),  # "make a decision", "make the bed"
    (r'\bget\s+(?:a|an|the)\s+\w+', ['get']),  # "get a job", "get the point"
    (r'\bfeel\s+good', ['feel', 'good']),  # "feel good" (idiomatic)
    (r'\blook\s+(?:at|for|into)', ['look']),  # "look at", "look for"
]


def _get_spacy_model():
    """Lazy-load spaCy model with fallback handling."""
    global _nlp_model
    if not SPACY_AVAILABLE:
        return None
    
    if _nlp_model is None:
        try:
            _nlp_model = spacy.load("en_core_web_sm")
        except OSError:
            return None
    
    return _nlp_model


def _get_base_form(word: str, pos: str = "") -> Optional[str]:
    """Get base form of word for dictionary lookup."""
    # Simple lemmatization for common verb forms
    word_lower = word.lower()
    
    # Handle common verb endings
    if pos == "VERB" or not pos:
        # Try verb endings
        if word_lower.endswith("ing") and len(word_lower) > 4:
            return word_lower[:-3]
        elif word_lower.endswith("ed") and len(word_lower) > 3:
            return word_lower[:-2]
        elif word_lower.endswith("ies") and len(word_lower) > 4:
            return word_lower[:-3] + "y"
        elif word_lower.endswith("s") and len(word_lower) > 3 and not word_lower.endswith("ss"):
            # Remove 's' but avoid words ending in 'ss' like "class"
            return word_lower[:-1]
    
    return word_lower


def _should_replace_word(token, word_lower: str) -> bool:
    """Determine if word should be replaced based on POS and context."""
    # Check if word has POS restrictions
    if word_lower not in WORD_POS_MAPPING:
        return True  # No restrictions, can replace
    
    expected_pos = WORD_POS_MAPPING[word_lower]
    actual_pos = token.pos_
    
    # Check if actual POS matches expected POS
    if actual_pos not in expected_pos:
        return False  # Wrong part of speech, don't replace
    
    # Check for idiomatic expressions
    sentence_text = token.sent.text.lower()
    for pattern, protected_words in IDIOMATIC_PATTERNS:
        if word_lower in protected_words:
            match = re.search(pattern, sentence_text)
            if match:
                # Calculate token position relative to sentence start
                token_start_in_sent = token.idx - token.sent.start_char
                token_end_in_sent = token_start_in_sent + len(token.text)
                # If token is within the matched idiomatic expression, don't replace
                if match.start() <= token_end_in_sent and match.end() >= token_start_in_sent:
                    return False
    
    return True


def _get_contextual_replacement(token, word_lower: str, replacements: List[str]) -> Optional[str]:
    """Select best replacement based on context."""
    if not replacements:
        return None
    
    # For now, return first replacement
    # Future enhancement: use word embeddings or semantic similarity
    # to select the most contextually appropriate replacement
    return replacements[0]


def strengthen_word(word: str, context: str = "") -> str:
    """
    Replace weak words with stronger alternatives using context-aware POS tagging.
    
    Uses spaCy for POS tagging when available to ensure replacements match
    grammatical context. Prevents incorrect replacements in idiomatic expressions
    (e.g., "run a business" vs "run quickly"). Falls back to simple replacement
    when NLP unavailable.
    
    Context-aware features:
    - POS tagging ensures words are only replaced when they match expected grammatical role
    - Idiomatic expression detection preserves phrases like "run a business", "make a decision"
    - Verb inflection preservation maintains grammatical correctness
    
    Args:
        word: The word to potentially strengthen
        context: Optional context sentence for better replacement selection.
                 When provided, uses NLP to analyze word's role in context.
        
    Returns:
        Strengthened word or original if no replacement found or context suggests preservation
        
    Example:
        >>> strengthen_word("run", "I run a business.")
        "run"  # Preserved due to idiomatic expression
        >>> strengthen_word("run", "I run quickly.")
        "sprint"  # Replaced with stronger verb
    """
    word_lower = word.lower()
    
    if word_lower not in WEAK_WORD_REPLACEMENTS:
        return word
    
    replacements = WEAK_WORD_REPLACEMENTS[word_lower]
    if not replacements:
        return word
    
    # Use NLP context if available
    if context:
        nlp = _get_spacy_model()
        if nlp:
            doc = nlp(context)
            for token in doc:
                if token.text.lower() == word_lower or _get_base_form(token.text, token.pos_) == word_lower:
                    if _should_replace_word(token, word_lower):
                        replacement = _get_contextual_replacement(token, word_lower, replacements)
                        if replacement:
                            # Preserve capitalization
                            if word[0].isupper():
                                replacement = replacement.capitalize()
                            return replacement
                    return word  # Don't replace if context suggests not to
    
    # Fallback: return first replacement (original behavior)
    replacement = replacements[0]
    if word[0].isupper():
        replacement = replacement.capitalize()
    return replacement


def remove_fillers(text: str) -> str:
    """
    Remove filler words and phrases from text.
    
    Args:
        text: Text to clean
        
    Returns:
        Text with fillers removed
    """
    cleaned = text
    
    # Replace weak phrases first (before removing fillers that might interfere)
    for weak, strong in WEAK_PHRASES.items():
        cleaned = re.sub(r'\b' + re.escape(weak) + r'\b', strong, cleaned, flags=re.IGNORECASE)
    
    # Then remove filler patterns
    for pattern in COMPILED_FILLER_PATTERNS:
        cleaned = pattern.sub('', cleaned)
    
    # Clean up extra spaces
    return clean_whitespace(cleaned)


def strengthen_verbs(text: str) -> str:
    """
    Identify and strengthen weak verbs in text using POS tagging.
    
    Uses spaCy to identify actual verbs and only replaces those,
    preventing incorrect replacements in idiomatic expressions.
    
    Args:
        text: Text to strengthen
        
    Returns:
        Text with stronger verbs
    """
    nlp = _get_spacy_model()
    
    if not nlp:
        # Fallback to regex-based approach with idiomatic expression checking
        text_lower = text.lower()
        words = text.split()
        strengthened = []
        
        for i, word in enumerate(words):
            word_clean = re.sub(r'[^\w]', '', word.lower())
            
            # Check base form for verb inflections
            base_form = _get_base_form(word_clean)
            check_words = [word_clean]
            if base_form and base_form != word_clean:
                check_words.append(base_form)
            
            # Check if word should be skipped due to idiomatic expression
            should_skip = False
            for pattern, protected_words in IDIOMATIC_PATTERNS:
                if word_clean in protected_words or (base_form and base_form in protected_words):
                    # Check if this word is part of an idiomatic expression
                    # Build a context around the word
                    context_start = max(0, i - 2)
                    context_end = min(len(words), i + 3)
                    context = ' '.join(words[context_start:context_end]).lower()
                    if re.search(pattern, context):
                        should_skip = True
                        break
            
            # Check if any form of the word is in replacement dictionary
            found_replacement = False
            replacement_word = None
            for check_word in check_words:
                if check_word in WEAK_WORD_REPLACEMENTS:
                    replacement_word = check_word
                    found_replacement = True
                    break
            
            if should_skip or not found_replacement:
                strengthened.append(word)
            else:
                replacements = WEAK_WORD_REPLACEMENTS[replacement_word]
                if not replacements:
                    # Empty list means remove the word
                    continue
                
                replacement = replacements[0]
                
                # Preserve verb inflections (e.g., "thinks" -> "contemplates")
                if word_clean.endswith('s') and not replacement.endswith('s') and len(word_clean) > 3:
                    # Check if it's a verb form (simple heuristic)
                    if base_form and base_form in ["think", "walk", "run", "look", "say", "feel", "get", "make"]:
                        replacement += 's'
                
                if word[0].isupper():
                    replacement = replacement.capitalize()
                if not word[-1].isalnum():
                    replacement += word[-1]
                strengthened.append(replacement)
        
        return ' '.join(strengthened)
    
    # Use NLP for context-aware replacement
    doc = nlp(text)
    replacements_to_apply: List[Tuple[int, int, str]] = []
    
    for token in doc:
        word_lower = token.text.lower()
        base_form = _get_base_form(token.text, token.pos_)
        
        # Check if base form or exact word is in replacement dictionary
        check_words = [word_lower, base_form] if base_form else [word_lower]
        
        for check_word in check_words:
            if check_word in WEAK_WORD_REPLACEMENTS:
                # Only replace if it's actually a verb (for verb replacements)
                if check_word in ["walk", "run", "look", "say", "think", "feel", "get", "make"]:
                    if token.pos_ != "VERB":
                        continue
                
                # Check if should replace based on context
                if _should_replace_word(token, check_word):
                    replacements = WEAK_WORD_REPLACEMENTS[check_word]
                    if not replacements:
                        # Empty list means remove the word
                        replacements_to_apply.append((token.idx, token.idx + len(token.text), ""))
                    else:
                        replacement = _get_contextual_replacement(token, check_word, replacements)
                        if replacement:
                            # Preserve verb inflections
                            if token.text.lower().endswith('s') and not replacement.endswith('s') and len(token.text) > 3:
                                if check_word in ["think", "walk", "run", "look", "say", "feel", "get", "make"]:
                                    replacement += 's'
                            
                            # Preserve capitalization
                            if token.text[0].isupper():
                                replacement = replacement.capitalize()
                            replacements_to_apply.append((token.idx, token.idx + len(token.text), replacement))
                break
    
    # Apply replacements from end to start to preserve indices
    result = text
    for start, end, replacement in sorted(replacements_to_apply, reverse=True):
        result = result[:start] + replacement + result[end:]
    
    return result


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

