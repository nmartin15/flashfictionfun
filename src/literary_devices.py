"""
Literary device injection for enhanced creativity and resonance.
"""
import random
from typing import List, Dict, Optional
from .text_utils import split_sentences, join_sentences, insert_sentence, modify_sentence, clean_whitespace


# Sensory detail templates
SENSORY_TEMPLATES = {
    "sight": [
        "the {color} {object} {action}",
        "{light} {quality} {scene}",
        "{detail} caught the eye",
        "shadows {movement}",
    ],
    "sound": [
        "the {sound} of {source}",
        "{noise} {action} through {space}",
        "silence broken by {sound}",
        "the echo of {sound}",
    ],
    "texture": [
        "the {texture} of {surface}",
        "{feeling} {material} against {surface}",
        "rough {object} in {context}",
        "smooth {object} {action}",
    ],
    "smell": [
        "the scent of {source}",
        "{odor} {quality} in the air",
        "the smell of {memory}",
        "{fragrance} {action}",
    ],
    "taste": [
        "the taste of {flavor}",
        "{taste} {quality} on the tongue",
        "bitter {substance}",
        "sweet {memory}",
    ],
}

# Metaphor and simile templates
METAPHOR_TEMPLATES = [
    "{subject} was {comparison}",
    "{subject} like {comparison}",
    "{subject} as {comparison}",
    "{subject}, a {comparison}",
    "{subject} became {comparison}",
]

# Ambiguity phrases
AMBIGUITY_PHRASES = [
    "perhaps",
    "maybe",
    "it seemed",
    "almost as if",
    "could have been",
    "might have",
    "in a way",
    "somehow",
]


def add_sensory_detail(text: str, sense: Optional[str] = None, context: Optional[str] = None) -> str:
    """
    Add sensory details to text.
    
    Args:
        text: Text to enhance
        sense: Specific sense to add (sight, sound, texture, smell, taste) or None for random
        context: Context for appropriate sensory details
        
    Returns:
        Text with sensory details added
    """
    if sense is None:
        sense = random.choice(list(SENSORY_TEMPLATES.keys()))
    
    templates = SENSORY_TEMPLATES.get(sense, SENSORY_TEMPLATES["sight"])
    template = random.choice(templates)
    
    # Fill template with appropriate details
    details = {
        "color": random.choice(["red", "blue", "dark", "pale", "bright", "dull"]),
        "object": random.choice(["shape", "form", "figure", "shadow"]),
        "action": random.choice(["moved", "shifted", "appeared", "vanished"]),
        "light": random.choice(["dim", "bright", "flickering", "steady"]),
        "quality": random.choice(["illuminated", "cast", "revealed"]),
        "scene": random.choice(["the room", "the space", "everything"]),
        "detail": random.choice(["Something", "A detail", "A mark"]),
        "movement": random.choice(["danced", "crept", "spread"]),
        "sound": random.choice(["whisper", "crack", "rustle", "hum"]),
        "source": random.choice(["wind", "footsteps", "breath"]),
        "noise": random.choice(["A sound", "A noise", "Something"]),
        "space": random.choice(["the room", "the air", "the distance"]),
        "texture": random.choice(["rough", "smooth", "cold", "warm"]),
        "surface": random.choice(["skin", "fabric", "wood", "stone"]),
        "feeling": random.choice(["rough", "smooth", "cold"]),
        "material": random.choice(["fabric", "metal", "wood"]),
        "context": random.choice(["hand", "fingers", "touch"]),
        "odor": random.choice(["A smell", "An odor", "A scent"]),
        "fragrance": random.choice(["The scent", "The aroma"]),
        "memory": random.choice(["the past", "childhood", "home"]),
        "flavor": random.choice(["metal", "salt", "bitter", "sweet"]),
        "substance": random.choice(["taste", "flavor"]),
        "taste": random.choice(["metal", "salt", "bitter", "sweet"]),
    }
    
    sensory_phrase = template.format(**details)
    
    # Insert into text (add at end of first sentence)
    return modify_sentence(text, 0, f". {sensory_phrase.capitalize()}.", position="end")


def add_metaphor(text: str, subject: Optional[str] = None) -> str:
    """
    Add a metaphor or simile to text.
    
    Args:
        text: Text to enhance
        subject: Subject of the metaphor (extracted from text if None)
        
    Returns:
        Text with metaphor added
    """
    if subject is None:
        # Extract a noun from text (simple heuristic)
        words = text.split()
        # Look for capitalized words or common nouns
        for word in words:
            if word[0].isupper() and len(word) > 3:
                subject = word
                break
        if not subject:
            subject = "it"
    
    template = random.choice(METAPHOR_TEMPLATES)
    
    comparisons = [
        "a storm gathering",
        "a door closing",
        "a memory fading",
        "a shadow lengthening",
        "a flame flickering",
        "a weight lifting",
        "a chain breaking",
        "a wall crumbling",
    ]
    
    comparison = random.choice(comparisons)
    metaphor = template.format(subject=subject, comparison=comparison)
    
    # Add to text (insert after first sentence)
    return modify_sentence(text, 0, f". {metaphor.capitalize()}.", position="end")


def add_ambiguity(text: str, level: int = 1) -> str:
    """
    Add ambiguity and subtext to text.
    
    Args:
        text: Text to make more ambiguous
        level: Level of ambiguity (1-3)
        
    Returns:
        Text with added ambiguity
    """
    sentences = split_sentences(text)
    modified = []
    
    for i, sentence in enumerate(sentences):
        # Add ambiguity phrases
        if level >= 1 and random.random() < 0.3:
            phrase = random.choice(AMBIGUITY_PHRASES)
            # Insert at beginning or middle
            words = sentence.split()
            if len(words) > 3:
                insert_pos = random.randint(1, len(words) - 2)
                words.insert(insert_pos, phrase)
                sentence = ' '.join(words)
        
        modified.append(sentence)
    
    return join_sentences(modified)


def add_symbolism(text: str, symbol: Optional[str] = None) -> str:
    """
    Add symbolic elements to text.
    
    Args:
        text: Text to enhance with symbolism
        symbol: Specific symbol to use (generated if None)
        
    Returns:
        Text with symbolic elements
    """
    if symbol is None:
        symbols = [
            "a key without a lock",
            "a door left ajar",
            "a candle in the wind",
            "a mirror reflecting nothing",
            "a clock stopped at midnight",
            "a letter never sent",
            "a photograph fading",
        ]
        symbol = random.choice(symbols)
    
    # Add symbolic element (insert before last sentence)
    symbol_sentence = f"{symbol.capitalize()}."
    return insert_sentence(text, symbol_sentence, before_last=True)


def inject_literary_devices(
    text: str,
    include_sensory: bool = True,
    include_metaphor: bool = True,
    include_ambiguity: bool = True,
    include_symbolism: bool = False
) -> str:
    """
    Comprehensive literary device injection.
    
    Args:
        text: Text to enhance
        include_sensory: Whether to add sensory details
        include_metaphor: Whether to add metaphors
        include_ambiguity: Whether to add ambiguity
        include_symbolism: Whether to add symbolism
        
    Returns:
        Text enhanced with literary devices
    """
    enhanced = text
    
    if include_sensory:
        enhanced = add_sensory_detail(enhanced)
    
    if include_metaphor:
        enhanced = add_metaphor(enhanced)
    
    if include_ambiguity:
        enhanced = add_ambiguity(enhanced, level=1)
    
    if include_symbolism and random.random() < 0.5:  # 50% chance
        enhanced = add_symbolism(enhanced)
    
    return enhanced

