"""
Voice and style parameters for narrative control.
"""
import re
import random
from typing import Dict, Optional, List, Tuple
from enum import Enum
from .text_utils import split_sentences, join_sentences, clean_whitespace, modify_sentence

# Try to import spaCy for NLP-based pronoun resolution
try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False

# Lazy-loaded spaCy model
_nlp_model = None


class NarrativeVoice(Enum):
    """Narrative voice options."""
    FIRST_PERSON = "first_person"  # I, me, my
    SECOND_PERSON = "second_person"  # You, your
    THIRD_PERSON_LIMITED = "third_person_limited"  # He/she, focused on one character
    THIRD_PERSON_OMNISCIENT = "third_person_omniscient"  # He/she, all-knowing
    THIRD_PERSON_OBJECTIVE = "third_person_objective"  # He/she, external observer


class Tone(Enum):
    """Tone options for flash fiction."""
    DARK = "dark"
    WHIMSICAL = "whimsical"
    MELANCHOLIC = "melancholic"
    URGENT = "urgent"
    NOSTALGIC = "nostalgic"
    HOPEFUL = "hopeful"
    MYSTERIOUS = "mysterious"
    IRONIC = "ironic"
    INTROSPECTIVE = "introspective"


# Tone-specific word choices
TONE_WORDS = {
    Tone.DARK: {
        "adjectives": ["shadowed", "bleak", "hollow", "void", "empty"],
        "verbs": ["consumed", "devoured", "crushed", "shattered"],
        "nouns": ["darkness", "void", "abyss", "silence"],
    },
    Tone.WHIMSICAL: {
        "adjectives": ["playful", "quirky", "bizarre", "delightful"],
        "verbs": ["danced", "skipped", "twirled", "bounced"],
        "nouns": ["whimsy", "magic", "delight", "charm"],
    },
    Tone.MELANCHOLIC: {
        "adjectives": ["weary", "heavy", "distant", "faded"],
        "verbs": ["sighed", "drifted", "faded", "lingered"],
        "nouns": ["sorrow", "loss", "distance", "memory"],
    },
    Tone.URGENT: {
        "adjectives": ["sharp", "immediate", "pressing", "critical"],
        "verbs": ["rushed", "hurried", "raced", "dashed"],
        "nouns": ["urgency", "haste", "moment", "now"],
    },
    Tone.NOSTALGIC: {
        "adjectives": ["old", "faded", "distant", "remembered"],
        "verbs": ["remembered", "recalled", "revisited", "echoed"],
        "nouns": ["memory", "past", "yesterday", "then"],
    },
    Tone.HOPEFUL: {
        "adjectives": ["bright", "new", "fresh", "promising"],
        "verbs": ["emerged", "bloomed", "rose", "began"],
        "nouns": ["dawn", "light", "hope", "beginning"],
    },
    Tone.MYSTERIOUS: {
        "adjectives": ["hidden", "unknown", "secret", "veiled"],
        "verbs": ["whispered", "hinted", "suggested", "implied"],
        "nouns": ["mystery", "secret", "unknown", "shadow"],
    },
    Tone.IRONIC: {
        "adjectives": ["unexpected", "contrary", "opposite"],
        "verbs": ["defied", "contradicted", "surprised"],
        "nouns": ["irony", "twist", "reversal"],
    },
    Tone.INTROSPECTIVE: {
        "adjectives": ["deep", "internal", "reflective", "contemplative"],
        "verbs": ["pondered", "considered", "reflected", "examined"],
        "nouns": ["thought", "reflection", "contemplation", "mind"],
    },
}

# Sentence rhythm patterns
RHYTHM_PATTERNS = {
    "short_punchy": (3, 8),  # 3-8 words per sentence
    "medium": (8, 15),  # 8-15 words per sentence
    "long_flowing": (15, 25),  # 15-25 words per sentence
    "varied": "varied",  # Mix of lengths
}


def _get_spacy_model():
    """Lazy-load spaCy model with fallback handling."""
    global _nlp_model
    if not SPACY_AVAILABLE:
        return None
    
    if _nlp_model is None:
        try:
            _nlp_model = spacy.load("en_core_web_sm")
        except OSError:
            # Model not installed - return None to use fallback
            return None
    
    return _nlp_model


def _is_pronoun(token) -> bool:
    """Check if token is a pronoun using POS tagging."""
    return token.pos_ == "PRON" or token.tag_ in ["PRP", "PRP$", "WP", "WP$"]


def _get_pronoun_replacement(token, target_voice: NarrativeVoice) -> Optional[str]:
    """Get pronoun replacement for a specific token based on its grammatical role."""
    text_lower = token.text.lower()
    is_capitalized = token.text[0].isupper()
    
    if target_voice == NarrativeVoice.FIRST_PERSON:
        # Handle "her" based on POS tag: PRP$ (possessive) vs PRP (object)
        if text_lower == "her":
            if token.tag_ == "PRP$":  # Possessive determiner
                return "My" if is_capitalized else "my"
            else:  # Object pronoun
                return "me"
        elif text_lower == "his":
            return "My" if is_capitalized else "my"
        elif text_lower == "their":
            return "My" if is_capitalized else "my"
        elif text_lower in ["he", "she", "they"]:
            # "I" is always capitalized, but preserve sentence-start capitalization
            return "I" if is_capitalized else "I"
        elif text_lower == "him":
            return "me"
        elif text_lower == "them":
            return "me"
        elif text_lower in ["himself", "herself", "themselves"]:
            return "myself"
    
    elif target_voice == NarrativeVoice.SECOND_PERSON:
        if text_lower == "her":
            if token.tag_ == "PRP$":  # Possessive determiner
                return "Your" if is_capitalized else "your"
            else:  # Object pronoun
                return "you"
        elif text_lower in ["he", "she", "they", "i"]:
            return "You" if is_capitalized else "you"
        elif text_lower in ["him", "me", "them"]:
            return "you"
        elif text_lower in ["his", "my", "their"]:
            return "Your" if is_capitalized else "your"
        elif text_lower in ["himself", "herself", "themselves", "myself"]:
            if text_lower == "themselves":
                return "yourselves"
            return "yourself"
    
    return None


def _convert_voice_nlp(text: str, target_voice: NarrativeVoice) -> str:
    """
    Convert voice using spaCy for context-aware pronoun resolution.
    
    Uses POS tagging to distinguish between:
    - Possessive determiners (PRP$): "her house" -> "my house"
    - Object pronouns (PRP): "gave her" -> "gave me"
    - Subject pronouns (PRP): "she went" -> "I went"
    
    This provides more accurate conversions than regex, especially for ambiguous cases
    like "her" which can be either possessive or object pronoun.
    """
    nlp = _get_spacy_model()
    if not nlp:
        return _convert_voice_regex(text, target_voice)
    
    doc = nlp(text)
    # Collect replacements as (start, end, replacement) tuples
    # Using character offsets from doc
    replacements_to_apply: List[Tuple[int, int, str]] = []
    
    for token in doc:
        # Check if this is a pronoun that needs replacement
        if _is_pronoun(token):
            replacement = _get_pronoun_replacement(token, target_voice)
            if replacement:
                # Use token's character offset in the original text
                start = token.idx
                end = token.idx + len(token.text)
                replacements_to_apply.append((start, end, replacement))
    
    # Apply replacements from end to start to preserve character indices
    # This ensures earlier replacements don't affect later indices
    result = text
    for start, end, replacement in sorted(replacements_to_apply, reverse=True):
        result = result[:start] + replacement + result[end:]
    
    return result


def _convert_voice_regex(text: str, target_voice: NarrativeVoice) -> str:
    """Fallback regex-based voice conversion."""
    if target_voice == NarrativeVoice.FIRST_PERSON:
        text = re.sub(r'\bhe\b', 'I', text)
        text = re.sub(r'\bshe\b', 'I', text)
        text = re.sub(r'\bthey\b', 'I', text)
        text = re.sub(r'\bHe\b', 'I', text)
        text = re.sub(r'\bShe\b', 'I', text)
        text = re.sub(r'\bThey\b', 'I', text)
        text = re.sub(r'\bhis\b', 'my', text)
        text = re.sub(r'\bher\b', 'my', text)
        text = re.sub(r'\btheir\b', 'my', text)
        text = re.sub(r'\bHis\b', 'My', text)
        text = re.sub(r'\bHer\b', 'My', text)
        text = re.sub(r'\bTheir\b', 'My', text)
    
    elif target_voice == NarrativeVoice.SECOND_PERSON:
        text = re.sub(r'\bhe\b', 'you', text)
        text = re.sub(r'\bshe\b', 'you', text)
        text = re.sub(r'\bthey\b', 'you', text)
        text = re.sub(r'\bI\b', 'you', text)
        text = re.sub(r'\bHe\b', 'You', text)
        text = re.sub(r'\bShe\b', 'You', text)
        text = re.sub(r'\bThey\b', 'You', text)
        text = re.sub(r'\bmy\b', 'your', text)
        text = re.sub(r'\bMy\b', 'Your', text)
    
    return text


def convert_voice(text: str, target_voice: NarrativeVoice) -> str:
    """
    Convert text to a different narrative voice using NLP for accurate pronoun resolution.
    
    Uses spaCy for context-aware pronoun replacement when available, falls back to regex.
    
    Args:
        text: Text to convert
        target_voice: Target narrative voice
        
    Returns:
        Text converted to target voice
    """
    if not text:
        return text
    
    # Use NLP-based conversion if available, otherwise fall back to regex
    return _convert_voice_nlp(text, target_voice)


def apply_tone(text: str, tone: Tone, strength: float = 0.3) -> str:
    """
    Apply a specific tone to text.
    
    Args:
        text: Text to tone
        tone: Target tone
        strength: How strongly to apply tone (0.0 to 1.0)
        
    Returns:
        Text with tone applied
    """
    # Get tone-specific words
    tone_words = TONE_WORDS.get(tone, {})
    
    # For now, this is a placeholder
    # Full implementation would replace words with tone-appropriate alternatives
    # and adjust sentence structure
    
    # Simple: add tone word at beginning or end
    if random.random() < strength:
        tone_adjective = random.choice(tone_words.get("adjectives", ["subtle"]))
        # Add as opening modifier
        text = modify_sentence(text, 0, f"{tone_adjective.capitalize()},", position="start")
    
    return text


def adjust_pacing(text: str, rhythm: str = "varied") -> str:
    """
    Adjust sentence pacing and rhythm.
    
    Args:
        text: Text to adjust
        rhythm: Rhythm pattern (short_punchy, medium, long_flowing, varied)
        
    Returns:
        Text with adjusted pacing
    """
    sentences = split_sentences(text)
    adjusted = []
    
    for sentence in sentences:
        word_count = len(sentence.split())
        
        if rhythm == "short_punchy":
            # Break long sentences into shorter ones
            if word_count > 8:
                words = sentence.split()
                mid = len(words) // 2
                adjusted.append(' '.join(words[:mid]))
                adjusted.append(' '.join(words[mid:]))
            else:
                adjusted.append(sentence)
        
        elif rhythm == "long_flowing":
            # Combine short sentences (simplified)
            if word_count < 8 and len(adjusted) > 0:
                adjusted[-1] = adjusted[-1] + ", " + sentence.lower()
            else:
                adjusted.append(sentence)
        
        else:  # varied or medium - keep as is
            adjusted.append(sentence)
    
    return join_sentences(adjusted)


def apply_voice_style(
    text: str,
    voice: Optional[NarrativeVoice] = None,
    tone: Optional[Tone] = None,
    pacing: Optional[str] = None
) -> str:
    """
    Apply comprehensive voice and style parameters.
    
    Args:
        text: Text to style
        voice: Narrative voice (None to keep original)
        tone: Tone to apply (None to keep original)
        pacing: Pacing pattern (None to keep original)
        
    Returns:
        Text with voice and style applied
    """
    styled = text
    
    if voice:
        styled = convert_voice(styled, voice)
    
    if tone:
        styled = apply_tone(styled, tone)
    
    if pacing:
        styled = adjust_pacing(styled, pacing)
    
    return styled


def get_voice_config() -> Dict:
    """
    Get a random voice configuration.
    
    Returns:
        Dictionary with voice, tone, and pacing settings
    """
    return {
        "voice": random.choice(list(NarrativeVoice)),
        "tone": random.choice(list(Tone)),
        "pacing": random.choice(["short_punchy", "medium", "varied"]),
    }

