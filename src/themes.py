"""
Thematic layering for depth and resonance in flash fiction.
"""
import random
import re
from typing import Dict, List, Optional
from .text_utils import split_sentences, join_sentences, insert_sentence, modify_sentence, clean_whitespace


# Common themes for flash fiction
THEMES = [
    "loss and memory",
    "time and change",
    "connection and isolation",
    "truth and deception",
    "choice and consequence",
    "hope and despair",
    "identity and transformation",
    "love and sacrifice",
    "freedom and constraint",
    "past and present",
]

# Theme-specific symbols and motifs
THEME_SYMBOLS = {
    "loss and memory": ["photograph", "letter", "keepsake", "echo", "shadow"],
    "time and change": ["clock", "season", "tide", "fading", "decay"],
    "connection and isolation": ["door", "window", "bridge", "distance", "wall"],
    "truth and deception": ["mirror", "mask", "veil", "secret", "reveal"],
    "choice and consequence": ["crossroads", "path", "door", "key", "chain"],
    "hope and despair": ["light", "dawn", "darkness", "candle", "star"],
    "identity and transformation": ["mask", "mirror", "reflection", "change", "metamorphosis"],
    "love and sacrifice": ["gift", "offering", "cost", "price", "exchange"],
    "freedom and constraint": ["cage", "chain", "key", "door", "barrier"],
    "past and present": ["memory", "echo", "ghost", "shadow", "trace"],
}

# Subtext phrases that add depth
SUBTEXT_PHRASES = [
    "beneath the surface",
    "unspoken",
    "between the lines",
    "what went unsaid",
    "the truth hidden",
    "more than met the eye",
    "deeper than words",
]


def identify_theme(text: str) -> Optional[str]:
    """
    Identify potential themes in text.
    
    Args:
        text: Text to analyze
        
    Returns:
        Identified theme or None
    """
    text_lower = text.lower()
    
    # Check for theme indicators
    for theme in THEMES:
        theme_words = theme.split()
        if any(word in text_lower for word in theme_words):
            return theme
    
    # Check for symbols
    for theme, symbols in THEME_SYMBOLS.items():
        if any(symbol in text_lower for symbol in symbols):
            return theme
    
    return None


def add_theme_layer(text: str, theme: Optional[str] = None) -> str:
    """
    Add thematic layer to text.
    
    Args:
        text: Text to enhance
        theme: Specific theme to layer (auto-detect if None)
        
    Returns:
        Text with thematic layer added
    """
    if theme is None:
        theme = identify_theme(text)
        if theme is None:
            theme = random.choice(THEMES)
    
    # Get theme symbols
    symbols = THEME_SYMBOLS.get(theme, [])
    if symbols:
        symbol = random.choice(symbols)
        # Add symbol reference (subtle)
        symbol_phrase = f"{symbol.capitalize()} appeared, or seemed to."
        text = insert_sentence(text, symbol_phrase, before_last=True)
    
    return text


def add_subtext(text: str, level: int = 1) -> str:
    """
    Add subtext and double meanings.
    
    Args:
        text: Text to add subtext to
        level: Level of subtext (1-3)
        
    Returns:
        Text with subtext added
    """
    sentences = split_sentences(text)
    enhanced = []
    
    for sentence in sentences:
        # Add subtext phrase occasionally
        if level >= 1 and random.random() < 0.2:
            subtext = random.choice(SUBTEXT_PHRASES)
            # Add as parenthetical or modifier
            words = sentence.split()
            if len(words) > 3:
                insert_pos = random.randint(len(words) - 3, len(words) - 1)
                words.insert(insert_pos, f"({subtext})")
                sentence = ' '.join(words)
        
        enhanced.append(sentence)
    
    return join_sentences(enhanced)


def create_resonance(text: str, element: str, variations: int = 2) -> str:
    """
    Create resonance through repetition and variation.
    
    Args:
        text: Text to enhance
        element: Element to repeat/vary (word, phrase, image)
        variations: Number of variations to create
        
    Returns:
        Text with resonant elements
    """
    # Find element in text
    if element.lower() in text.lower():
        sentences = split_sentences(text)
        
        # Add variation at strategic points
        for i in range(min(variations, len(sentences) - 1)):
            variation = f"{element.capitalize()} again, or something like it."
            text = insert_sentence(text, variation, after_sentence=i)
            # Re-split after insertion
            sentences = split_sentences(text)
    
    return text


def add_double_meaning(text: str, phrase: str, alternative_meaning: str) -> str:
    """
    Add a phrase with double meaning.
    
    Args:
        text: Text to enhance
        phrase: Phrase that can have double meaning
        alternative_meaning: The alternative interpretation
        
    Returns:
        Text with double meaning added
    """
    double_meaning_sentence = f"{phrase.capitalize()} — {alternative_meaning}."
    return insert_sentence(text, double_meaning_sentence, before_last=True)


def layer_themes(
    text: str,
    theme: Optional[str] = None,
    add_subtext_layer: bool = True,
    create_resonance_pattern: bool = False
) -> str:
    """
    Comprehensive thematic layering.
    
    Args:
        text: Text to layer with themes
        theme: Specific theme (auto-detect if None)
        add_subtext_layer: Whether to add subtext
        create_resonance_pattern: Whether to create resonance
        
    Returns:
        Text with thematic layers added
    """
    layered = text
    
    # Add theme layer
    layered = add_theme_layer(layered, theme)
    
    # Add subtext
    if add_subtext_layer:
        layered = add_subtext(layered, level=1)
    
    # Create resonance if requested
    if create_resonance_pattern:
        # Extract a key word/phrase for resonance
        words = layered.split()
        if len(words) > 5:
            key_element = words[random.randint(0, len(words) - 1)]
            layered = create_resonance(layered, key_element, variations=1)
    
    return layered


def get_theme_suggestions(text: str) -> List[str]:
    """
    Suggest themes that could work with the text.
    
    Args:
        text: Text to analyze
        
    Returns:
        List of suggested themes
    """
    identified = identify_theme(text)
    suggestions = [identified] if identified else []
    
    # Add complementary themes
    if "loss" in text.lower() or "memory" in text.lower():
        suggestions.append("time and change")
        suggestions.append("connection and isolation")
    
    if "choice" in text.lower() or "decide" in text.lower():
        suggestions.append("choice and consequence")
        suggestions.append("freedom and constraint")
    
    # Remove duplicates and None
    suggestions = [s for s in suggestions if s]
    suggestions = list(set(suggestions))
    
    # If no suggestions, return a few random ones
    if not suggestions:
        suggestions = random.sample(THEMES, min(3, len(THEMES)))
    
    return suggestions

