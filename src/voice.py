"""
Voice and style parameters for narrative control.
"""
import random
from typing import Dict, Optional
from enum import Enum
from .text_utils import split_sentences, join_sentences, clean_whitespace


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


def convert_voice(text: str, target_voice: NarrativeVoice) -> str:
    """
    Convert text to a different narrative voice.
    
    Args:
        text: Text to convert
        target_voice: Target narrative voice
        
    Returns:
        Text converted to target voice
    """
    # This is a simplified conversion - full implementation would require NLP
    # For now, provide basic transformations
    
    if target_voice == NarrativeVoice.FIRST_PERSON:
        # Convert third person to first person (simple heuristic)
        text = text.replace(" he ", " I ")
        text = text.replace(" she ", " I ")
        text = text.replace(" they ", " I ")
        text = text.replace(" He ", " I ")
        text = text.replace(" She ", " I ")
        text = text.replace(" They ", " I ")
        text = text.replace(" his ", " my ")
        text = text.replace(" her ", " my ")
        text = text.replace(" their ", " my ")
        text = text.replace(" His ", " My ")
        text = text.replace(" Her ", " My ")
        text = text.replace(" Their ", " My ")
    
    elif target_voice == NarrativeVoice.SECOND_PERSON:
        # Convert to second person
        text = text.replace(" he ", " you ")
        text = text.replace(" she ", " you ")
        text = text.replace(" they ", " you ")
        text = text.replace(" I ", " you ")
        text = text.replace(" He ", " You ")
        text = text.replace(" She ", " You ")
        text = text.replace(" They ", " You ")
        text = text.replace(" I ", " You ")
        text = text.replace(" my ", " your ")
        text = text.replace(" My ", " Your ")
    
    # Note: Full voice conversion would require more sophisticated NLP
    # This is a basic placeholder implementation
    
    return text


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

