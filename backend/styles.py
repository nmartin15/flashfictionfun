"""
Flash fiction style configurations grouped by category.
Each style is a template block with structural logic and processing rules.
"""
from typing import Dict, Optional, Callable

from utils import add_project_root_to_path

add_project_root_to_path()

from src.voice import Tone, NarrativeVoice
from src.style_processors import (
    StyleProcessor,
    # Form styles
    drabble_compression,
    epistolary_draft,
    dialogue_only_draft,
    list_story_draft,
    prose_poem_draft,
    prose_poem_compression,
    fragmentary_draft,
    twitterature_draft,
    # Genre styles
    horror_outline,
    horror_polish,
    romance_outline,
    speculative_outline,
    satirical_polish,
    # Stylistic approaches
    twist_ending_outline,
    twist_ending_polish,
    implied_narrative_polish,
    mood_piece_outline,
    mood_piece_polish,
    object_centered_outline,
    object_centered_polish,
    second_person_polish,
    minimalist_compression,
    minimalist_polish,
    maximalist_polish,
    stream_consciousness_polish,
)


class FlashFictionStyle:
    """
    Style configuration as template block with processing rules.
    Each style defines generation, compression, and polishing strategies.
    """
    
    def __init__(
        self,
        name: str,
        description: str,
        category: str,
        tone: Optional[Tone] = None,
        voice: Optional[NarrativeVoice] = None,
        pacing: Optional[str] = None,
        include_sensory: bool = True,
        include_metaphor: bool = True,
        include_ambiguity: bool = True,
        include_symbolism: bool = False,
        processor: Optional[StyleProcessor] = None,
    ):
        self.name = name
        self.description = description
        self.category = category
        self.tone = tone
        self.voice = voice
        self.pacing = pacing
        self.include_sensory = include_sensory
        self.include_metaphor = include_metaphor
        self.include_ambiguity = include_ambiguity
        self.include_symbolism = include_symbolism
        self.processor = processor
    
    def to_dict(self) -> Dict:
        """Convert style to dictionary for API response."""
        return {
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "tone": self.tone.value if self.tone else None,
            "voice": self.voice.value if self.voice else None,
            "pacing": self.pacing,
            "include_sensory": self.include_sensory,
            "include_metaphor": self.include_metaphor,
            "include_ambiguity": self.include_ambiguity,
            "include_symbolism": self.include_symbolism,
            "has_processor": self.processor is not None,
        }
    
    def get_target_words(self) -> int:
        """Get target word count for this style."""
        if self.processor:
            return self.processor.target_words
        return 1000


# Form Styles
FORM_STYLES = {
    "micro-story": FlashFictionStyle(
        name="Micro-story",
        description="Ultra-compressed narrative",
        category="Form Styles",
        pacing="short_punchy",
        include_sensory=True,
        include_metaphor=True,
        include_ambiguity=True,
    ),
    "drabble": FlashFictionStyle(
        name="Drabble (100 words)",
        description="Exactly 100 words",
        category="Form Styles",
        pacing="short_punchy",
        include_sensory=False,
        include_metaphor=False,
        include_ambiguity=False,
        processor=StyleProcessor(
            name="Drabble",
            description="Exactly 100 words",
            category="Form Styles",
            target_words=100,
            compression_strategy=drabble_compression,
        ),
    ),
    "sudden-fiction": FlashFictionStyle(
        name="Sudden fiction",
        description="Immediate, urgent narrative",
        category="Form Styles",
        tone=Tone.URGENT,
        pacing="short_punchy",
        include_sensory=True,
        include_metaphor=False,
    ),
    "nanotale": FlashFictionStyle(
        name="Nanotale",
        description="Extremely brief, complete story",
        category="Form Styles",
        pacing="short_punchy",
        include_sensory=False,
        include_metaphor=True,
        include_ambiguity=True,
    ),
    "twitterature": FlashFictionStyle(
        name="Twitterature / Social media fiction",
        description="Social media format, conversational",
        category="Form Styles",
        voice=NarrativeVoice.FIRST_PERSON,
        pacing="short_punchy",
        include_sensory=False,
        include_metaphor=False,
        processor=StyleProcessor(
            name="Twitterature",
            description="Social media format",
            category="Form Styles",
            draft_template=twitterature_draft,
            target_words=280,  # Twitter limit
        ),
    ),
    "prose-poem": FlashFictionStyle(
        name="Prose poem",
        description="Poetic prose with rhythm",
        category="Form Styles",
        tone=Tone.MELANCHOLIC,
        pacing="long_flowing",
        include_sensory=True,
        include_metaphor=True,
        include_symbolism=True,
        processor=StyleProcessor(
            name="Prose poem",
            description="Line breaks, rhythm, imagery emphasis",
            category="Form Styles",
            draft_template=prose_poem_draft,
            compression_strategy=prose_poem_compression,
        ),
    ),
    "vignette": FlashFictionStyle(
        name="Vignette",
        description="Brief scene or moment",
        category="Form Styles",
        pacing="medium",
        include_sensory=True,
        include_metaphor=True,
    ),
    "sketch": FlashFictionStyle(
        name="Sketch",
        description="Quick character or scene sketch",
        category="Form Styles",
        pacing="medium",
        include_sensory=True,
        include_metaphor=False,
    ),
    "epistolary": FlashFictionStyle(
        name="Epistolary flash",
        description="Letter or document format",
        category="Form Styles",
        voice=NarrativeVoice.FIRST_PERSON,
        pacing="medium",
        include_sensory=False,
        include_metaphor=False,
        processor=StyleProcessor(
            name="Epistolary",
            description="Letter format",
            category="Form Styles",
            draft_template=epistolary_draft,
        ),
    ),
    "dialogue-only": FlashFictionStyle(
        name="Dialogue-only flash",
        description="Pure dialogue, no narration",
        category="Form Styles",
        pacing="short_punchy",
        include_sensory=False,
        include_metaphor=False,
        include_ambiguity=True,
        processor=StyleProcessor(
            name="Dialogue-only",
            description="Pure dialogue format",
            category="Form Styles",
            draft_template=dialogue_only_draft,
        ),
    ),
    "list-story": FlashFictionStyle(
        name="List story",
        description="Narrative as list",
        category="Form Styles",
        pacing="short_punchy",
        include_sensory=True,
        include_metaphor=False,
        processor=StyleProcessor(
            name="List story",
            description="List format",
            category="Form Styles",
            draft_template=list_story_draft,
        ),
    ),
    "fragmentary": FlashFictionStyle(
        name="Fragmentary / Ergodic",
        description="Non-linear, fragmented narrative",
        category="Form Styles",
        pacing="varied",
        include_sensory=True,
        include_metaphor=True,
        include_ambiguity=True,
        include_symbolism=True,
        processor=StyleProcessor(
            name="Fragmentary",
            description="Fragmented structure",
            category="Form Styles",
            draft_template=fragmentary_draft,
        ),
    ),
}

# Genre Styles
GENRE_STYLES = {
    "speculative": FlashFictionStyle(
        name="Speculative",
        description="Sci-fi, fantasy, dystopian",
        category="Genre Styles",
        tone=Tone.MYSTERIOUS,
        pacing="medium",
        include_sensory=True,
        include_metaphor=True,
        include_symbolism=True,
        processor=StyleProcessor(
            name="Speculative",
            description="World-building compressed, then conflict",
            category="Genre Styles",
            outline_template=speculative_outline,
        ),
    ),
    "horror": FlashFictionStyle(
        name="Horror",
        description="Dark, unsettling",
        category="Genre Styles",
        tone=Tone.DARK,
        pacing="varied",
        include_sensory=True,
        include_metaphor=True,
        include_ambiguity=True,
        processor=StyleProcessor(
            name="Horror",
            description="Tension escalation and sharp twist",
            category="Genre Styles",
            outline_template=horror_outline,
            polish_strategy=horror_polish,
        ),
    ),
    "romance": FlashFictionStyle(
        name="Romance",
        description="Emotional, intimate",
        category="Genre Styles",
        tone=Tone.HOPEFUL,
        pacing="medium",
        include_sensory=True,
        include_metaphor=True,
        processor=StyleProcessor(
            name="Romance",
            description="Setup → connection → disruption → resolution",
            category="Genre Styles",
            outline_template=romance_outline,
        ),
    ),
    "crime-noir": FlashFictionStyle(
        name="Crime / Noir",
        description="Hard-boiled, cynical",
        category="Genre Styles",
        tone=Tone.DARK,
        voice=NarrativeVoice.FIRST_PERSON,
        pacing="short_punchy",
        include_sensory=True,
        include_metaphor=False,
    ),
    "historical": FlashFictionStyle(
        name="Historical",
        description="Period-specific setting",
        category="Genre Styles",
        tone=Tone.NOSTALGIC,
        pacing="medium",
        include_sensory=True,
        include_metaphor=False,
    ),
    "realist": FlashFictionStyle(
        name="Realist",
        description="Grounded, authentic",
        category="Genre Styles",
        tone=Tone.INTROSPECTIVE,
        pacing="medium",
        include_sensory=True,
        include_metaphor=False,
        include_ambiguity=False,
    ),
    "surrealist": FlashFictionStyle(
        name="Surrealist",
        description="Dreamlike, illogical",
        category="Genre Styles",
        tone=Tone.MYSTERIOUS,
        pacing="varied",
        include_sensory=True,
        include_metaphor=True,
        include_ambiguity=True,
        include_symbolism=True,
    ),
    "magical-realism": FlashFictionStyle(
        name="Magical realism",
        description="Magic in everyday reality",
        category="Genre Styles",
        tone=Tone.INTROSPECTIVE,
        pacing="medium",
        include_sensory=True,
        include_metaphor=True,
        include_symbolism=True,
    ),
    "satirical": FlashFictionStyle(
        name="Satirical",
        description="Ironic, critical",
        category="Genre Styles",
        tone=Tone.IRONIC,
        pacing="varied",
        include_sensory=False,
        include_metaphor=True,
        include_ambiguity=True,
        processor=StyleProcessor(
            name="Satirical",
            description="Irony, exaggeration, critique in tone",
            category="Genre Styles",
            polish_strategy=satirical_polish,
        ),
    ),
    "experimental": FlashFictionStyle(
        name="Experimental",
        description="Unconventional structure",
        category="Genre Styles",
        pacing="varied",
        include_sensory=True,
        include_metaphor=True,
        include_ambiguity=True,
        include_symbolism=True,
    ),
}

# Stylistic Approaches
STYLISTIC_APPROACHES = {
    "twist-ending": FlashFictionStyle(
        name="Twist ending",
        description="Unexpected revelation",
        category="Stylistic Approaches",
        pacing="varied",
        include_sensory=True,
        include_metaphor=False,
        include_ambiguity=True,
        processor=StyleProcessor(
            name="Twist ending",
            description="Misdirection until final reversal",
            category="Stylistic Approaches",
            outline_template=twist_ending_outline,
            polish_strategy=twist_ending_polish,
        ),
    ),
    "implied-narrative": FlashFictionStyle(
        name="Implied narrative",
        description="Story between the lines",
        category="Stylistic Approaches",
        pacing="medium",
        include_sensory=True,
        include_metaphor=True,
        include_ambiguity=True,
        include_symbolism=True,
        processor=StyleProcessor(
            name="Implied narrative",
            description="Gaps for reader inference",
            category="Stylistic Approaches",
            polish_strategy=implied_narrative_polish,
        ),
    ),
    "character-sketch": FlashFictionStyle(
        name="Character sketch",
        description="Focus on character depth",
        category="Stylistic Approaches",
        tone=Tone.INTROSPECTIVE,
        pacing="medium",
        include_sensory=True,
        include_metaphor=False,
    ),
    "mood-piece": FlashFictionStyle(
        name="Mood piece",
        description="Atmosphere over plot",
        category="Stylistic Approaches",
        tone=Tone.MELANCHOLIC,
        pacing="long_flowing",
        include_sensory=True,
        include_metaphor=True,
        include_symbolism=True,
        processor=StyleProcessor(
            name="Mood piece",
            description="Sensory detail and atmosphere, minimal plot",
            category="Stylistic Approaches",
            outline_template=mood_piece_outline,
            polish_strategy=mood_piece_polish,
        ),
    ),
    "object-centered": FlashFictionStyle(
        name="Object-centered",
        description="Story revolves around object",
        category="Stylistic Approaches",
        pacing="medium",
        include_sensory=True,
        include_metaphor=True,
        include_symbolism=True,
        processor=StyleProcessor(
            name="Object-centered",
            description="Object description drives implied story",
            category="Stylistic Approaches",
            outline_template=object_centered_outline,
            polish_strategy=object_centered_polish,
        ),
    ),
    "second-person": FlashFictionStyle(
        name="Second-person",
        description="You are the character",
        category="Stylistic Approaches",
        voice=NarrativeVoice.SECOND_PERSON,
        pacing="medium",
        include_sensory=True,
        include_metaphor=True,
        processor=StyleProcessor(
            name="Second-person",
            description="Second person polish",
            category="Stylistic Approaches",
            polish_strategy=second_person_polish,
        ),
    ),
    "stream-of-consciousness": FlashFictionStyle(
        name="Stream-of-consciousness",
        description="Interior monologue flow",
        category="Stylistic Approaches",
        voice=NarrativeVoice.FIRST_PERSON,
        pacing="long_flowing",
        include_sensory=True,
        include_metaphor=True,
        include_ambiguity=True,
        processor=StyleProcessor(
            name="Stream-of-consciousness",
            description="Interior flow polish",
            category="Stylistic Approaches",
            polish_strategy=stream_consciousness_polish,
        ),
    ),
    "minimalist": FlashFictionStyle(
        name="Minimalist",
        description="Sparse, every word counts",
        category="Stylistic Approaches",
        pacing="short_punchy",
        include_sensory=False,
        include_metaphor=False,
        include_ambiguity=False,
        include_symbolism=False,
        processor=StyleProcessor(
            name="Minimalist",
            description="Stripped prose: short sentences, no adjectives",
            category="Stylistic Approaches",
            compression_strategy=minimalist_compression,
            polish_strategy=minimalist_polish,
            preserve_meaning=False,
        ),
    ),
    "maximalist": FlashFictionStyle(
        name="Maximalist",
        description="Rich, layered prose",
        category="Stylistic Approaches",
        pacing="long_flowing",
        include_sensory=True,
        include_metaphor=True,
        include_ambiguity=True,
        include_symbolism=True,
        processor=StyleProcessor(
            name="Maximalist",
            description="Dense imagery: long sentences, layered detail",
            category="Stylistic Approaches",
            polish_strategy=maximalist_polish,
        ),
    ),
}

# Combine all styles
ALL_STYLES = {**FORM_STYLES, **GENRE_STYLES, **STYLISTIC_APPROACHES}

# Default style
ALL_STYLES["default"] = FlashFictionStyle(
    name="Default",
    description="Balanced flash fiction",
    category="Default",
    pacing="varied",
    include_sensory=True,
    include_metaphor=True,
    include_ambiguity=True,
)


def get_style(style_name: str) -> FlashFictionStyle:
    """Get style configuration by name."""
    return ALL_STYLES.get(style_name.lower().replace(" ", "-"), ALL_STYLES["default"])


def list_styles_grouped() -> Dict[str, Dict]:
    """List all styles grouped by category.

    Default / Genre first — Form Styles (drabble, micro, etc.) last so the UI
    does not open on the most constrained options.
    """
    grouped = {
        "Default": {},
        "Genre Styles": {},
        "Stylistic Approaches": {},
        "Form Styles": {},
    }

    for key, style in ALL_STYLES.items():
        if style.category in grouped:
            grouped[style.category][key] = style.to_dict()

    return grouped


def list_styles() -> Dict[str, Dict]:
    """List all styles as flat dictionary (for backward compatibility)."""
    return {key: style.to_dict() for key, style in ALL_STYLES.items()}
