"""
Twist and resolution variety for flash fiction endings.
"""
import random
from typing import Dict, List, Optional
from enum import Enum
from .text_utils import format_template


class ResolutionType(Enum):
    """Types of resolutions/twists for flash fiction."""
    OPEN_ENDING = "open_ending"  # Ambiguous, reader decides
    EMOTIONAL_PUNCH = "emotional_punch"  # Strong emotional impact
    TWIST = "twist"  # Unexpected revelation
    IMPLIED_CONSEQUENCE = "implied_consequence"  # Suggestion of what happens next
    SUBVERTED_EXPECTATION = "subverted_expectation"  # Reader's assumption wrong
    REVELATION = "revelation"  # Important truth revealed
    IRONY = "irony"  # Situational or dramatic irony
    REVERSAL = "reversal"  # Complete turn of events


# Resolution templates
RESOLUTION_TEMPLATES = {
    ResolutionType.OPEN_ENDING: [
        "leaves {question} unanswered",
        "ends with {uncertainty}",
        "concludes with {ambiguity}",
        "finishes on {note}, leaving the rest to imagination",
    ],
    ResolutionType.EMOTIONAL_PUNCH: [
        "reveals {emotion} in a single moment",
        "ends with {feeling} that lingers",
        "concludes with {impact} that hits hard",
        "finishes with {revelation} that changes everything",
    ],
    ResolutionType.TWIST: [
        "reveals {truth} that changes the story",
        "twists with {revelation}",
        "turns on {discovery}",
        "ends with {surprise} no one saw coming",
    ],
    ResolutionType.IMPLIED_CONSEQUENCE: [
        "suggests {outcome} without stating it",
        "implies {consequence} through {detail}",
        "hints at {future} through {clue}",
        "leaves {possibility} hanging in the air",
    ],
    ResolutionType.SUBVERTED_EXPECTATION: [
        "defies expectation with {reality}",
        "proves {assumption} wrong",
        "reveals {truth} instead of {expected}",
        "turns {expectation} on its head",
    ],
    ResolutionType.REVELATION: [
        "reveals {truth} that was there all along",
        "uncovers {secret} hidden in plain sight",
        "discovers {fact} that changes everything",
        "realizes {understanding} in the final moment",
    ],
    ResolutionType.IRONY: [
        "ends with {ironic_situation}",
        "concludes with {ironic_twist}",
        "finishes with {ironic_revelation}",
        "reveals {ironic_truth}",
    ],
    ResolutionType.REVERSAL: [
        "completely reverses with {turn}",
        "turns everything around with {change}",
        "flips the story with {reversal}",
        "ends with {opposite} of what began",
    ],
}

# Emotional punch options
EMOTIONAL_PUNCHES = [
    "a moment of profound loss",
    "the weight of a choice made",
    "the echo of words left unsaid",
    "the realization of what was lost",
    "the cost of silence",
    "the price of truth",
    "a truth too late",
    "a connection missed",
    "a chance not taken",
]


def generate_resolution(
    resolution_type: Optional[ResolutionType] = None,
    conflict_type: Optional[str] = None,
    context: Optional[str] = None
) -> Dict[str, str]:
    """
    Generate a resolution or twist for flash fiction.
    
    Args:
        resolution_type: Type of resolution (random if None)
        conflict_type: Type of conflict (for context-appropriate resolution)
        context: Additional context for resolution
        
    Returns:
        Dictionary with resolution details
    """
    if resolution_type is None:
        resolution_type = random.choice(list(ResolutionType))
    
    # Select template
    templates = RESOLUTION_TEMPLATES[resolution_type]
    template = random.choice(templates)
    
    # Fill template with appropriate placeholders
    if resolution_type == ResolutionType.EMOTIONAL_PUNCH:
        punch = random.choice(EMOTIONAL_PUNCHES)
        resolution_desc = f"The story {template.format(emotion='grief', feeling='sadness', impact='loss', revelation=punch)}"
    else:
        resolution_desc = template.format(
            question="what happens next",
            uncertainty="doubt",
            ambiguity="mystery",
            note="a question",
            truth="a hidden truth",
            revelation="a secret",
            secret="a hidden secret",
            surprise="a revelation",
            outcome="consequences",
            consequence="what comes next",
            detail="a gesture",
            future="what follows",
            clue="a sign",
            possibility="what might be",
            reality="the truth",
            assumption="what seemed true",
            expected="what was expected",
            expectation="what was expected",
            fact="the reality",
            understanding="the truth",
            ironic_situation="irony",
            ironic_twist="an ironic turn",
            ironic_revelation="ironic truth",
            ironic_truth="irony",
            turn="a reversal",
            change="a shift",
            reversal="a complete change",
            opposite="the opposite",
            discovery="a discovery",
        )
    
    return {
        "type": resolution_type.value,
        "description": resolution_desc,
        "conflict_type": conflict_type,
    }


def create_twist(expectation: str, reality: str) -> Dict[str, str]:
    """
    Create a specific twist that subverts an expectation.
    
    Args:
        expectation: What the reader expects
        reality: What actually happens
        
    Returns:
        Dictionary with twist details
    """
    return {
        "type": ResolutionType.SUBVERTED_EXPECTATION.value,
        "expectation": expectation,
        "reality": reality,
        "description": f"Expects {expectation}, but finds {reality}",
    }


def create_open_ending(question: str, ambiguity: str) -> Dict[str, str]:
    """
    Create an open ending that leaves questions.
    
    Args:
        question: The unanswered question
        ambiguity: What remains ambiguous
        
    Returns:
        Dictionary with open ending details
    """
    return {
        "type": ResolutionType.OPEN_ENDING.value,
        "question": question,
        "ambiguity": ambiguity,
        "description": f"Leaves {question} unanswered, with {ambiguity} hanging",
    }


def match_resolution_to_conflict(conflict: Dict[str, str]) -> Dict[str, str]:
    """
    Generate a resolution that matches the conflict type.
    
    Args:
        conflict: Conflict dictionary from conflict.py
        
    Returns:
        Appropriate resolution dictionary
    """
    conflict_type = conflict.get("type", "internal")
    
    # Match resolution type to conflict type
    resolution_mapping = {
        "internal": [ResolutionType.REVELATION, ResolutionType.EMOTIONAL_PUNCH, ResolutionType.OPEN_ENDING],
        "external": [ResolutionType.TWIST, ResolutionType.REVERSAL, ResolutionType.IMPLIED_CONSEQUENCE],
        "moral": [ResolutionType.EMOTIONAL_PUNCH, ResolutionType.IMPLIED_CONSEQUENCE, ResolutionType.IRONY],
        "interpersonal": [ResolutionType.EMOTIONAL_PUNCH, ResolutionType.REVELATION, ResolutionType.OPEN_ENDING],
        "environmental": [ResolutionType.REVERSAL, ResolutionType.IMPLIED_CONSEQUENCE, ResolutionType.TWIST],
        "societal": [ResolutionType.SUBVERTED_EXPECTATION, ResolutionType.IRONY, ResolutionType.REVELATION],
    }
    
    available_types = resolution_mapping.get(conflict_type, list(ResolutionType))
    resolution_type = random.choice(available_types)
    
    return generate_resolution(
        resolution_type=resolution_type,
        conflict_type=conflict_type,
        context=conflict.get("description", "")
    )

