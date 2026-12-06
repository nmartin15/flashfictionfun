"""
Conflict-first scaffolding for flash fiction.
"""
import random
from typing import Dict, List, Optional
from enum import Enum
from .text_utils import format_template


class ConflictType(Enum):
    """Types of conflict in flash fiction."""
    INTERNAL = "internal"  # Character vs. self (doubt, fear, desire)
    EXTERNAL = "external"  # Character vs. other person
    MORAL = "moral"  # Character vs. ethical dilemma
    INTERPERSONAL = "interpersonal"  # Relationship tension
    ENVIRONMENTAL = "environmental"  # Character vs. nature/situation
    SOCIETAL = "societal"  # Character vs. society/norms


class ConflictIntensity(Enum):
    """Intensity levels for conflict."""
    SUBTLE = "subtle"  # Understated, implied
    MODERATE = "moderate"  # Clear but not overwhelming
    INTENSE = "intense"  # Strong, direct confrontation
    EXPLOSIVE = "explosive"  # Maximum tension, breaking point


# Conflict templates by type
CONFLICT_TEMPLATES = {
    ConflictType.INTERNAL: [
        "struggles with {emotion}",
        "fights against {desire}",
        "battles {fear}",
        "questions {belief}",
        "wrestles with {decision}",
    ],
    ConflictType.EXTERNAL: [
        "confronts {opponent}",
        "faces {threat}",
        "challenges {authority}",
        "resists {force}",
        "defies {expectation}",
    ],
    ConflictType.MORAL: [
        "chooses between {option_a} and {option_b}",
        "weighs {principle} against {consequence}",
        "grapples with {ethical_dilemma}",
        "must decide: {choice}",
    ],
    ConflictType.INTERPERSONAL: [
        "tension with {person}",
        "misunderstanding with {person}",
        "betrayal by {person}",
        "distance from {person}",
    ],
    ConflictType.ENVIRONMENTAL: [
        "trapped by {situation}",
        "overwhelmed by {force}",
        "struggles against {element}",
        "must survive {circumstance}",
    ],
    ConflictType.SOCIETAL: [
        "rejects {norm}",
        "defies {expectation}",
        "challenges {system}",
        "breaks {rule}",
    ],
}

# Unexpected conflict sources
UNEXPECTED_SOURCES = [
    "a memory that won't fade",
    "a choice made years ago",
    "something left unsaid",
    "a truth hidden in plain sight",
    "an assumption proven wrong",
    "a moment of recognition",
    "a pattern finally seen",
    "a connection suddenly made",
]


def generate_conflict(
    conflict_type: Optional[ConflictType] = None,
    intensity: Optional[ConflictIntensity] = None,
    use_unexpected: bool = False
) -> Dict[str, str]:
    """
    Generate a conflict for flash fiction.
    
    Args:
        conflict_type: Type of conflict (random if None)
        intensity: Intensity level (random if None)
        use_unexpected: Whether to use unexpected conflict source
        
    Returns:
        Dictionary with conflict details
    """
    if conflict_type is None:
        conflict_type = random.choice(list(ConflictType))
    
    if intensity is None:
        intensity = random.choice(list(ConflictIntensity))
    
    # Select conflict template
    templates = CONFLICT_TEMPLATES[conflict_type]
    template = random.choice(templates)
    
    # Generate conflict description
    if use_unexpected:
        source = random.choice(UNEXPECTED_SOURCES)
        conflict_desc = f"The character faces {source}"
    else:
        # Fill template with generic placeholders (could be enhanced with context)
        conflict_desc = template.format(
            emotion="doubt",
            desire="temptation",
            fear="the unknown",
            belief="everything they knew",
            decision="what to do next",
            opponent="an adversary",
            threat="danger",
            authority="power",
            force="pressure",
            expectation="the norm",
            option_a="right and wrong",
            option_b="two wrongs",
            principle="honor",
            consequence="survival",
            ethical_dilemma="a moral choice",
            choice="act or wait",
            person="a loved one",
            situation="circumstances",
            element="nature",
            circumstance="adversity",
            norm="tradition",
            system="the establishment",
            rule="convention",
        )
    
    return {
        "type": conflict_type.value,
        "intensity": intensity.value,
        "description": conflict_desc,
        "is_unexpected": use_unexpected,
    }


def escalate_conflict(base_conflict: Dict[str, str], escalation_level: int = 1) -> Dict[str, str]:
    """
    Escalate a conflict to increase tension.
    
    Args:
        base_conflict: Base conflict dictionary
        escalation_level: How much to escalate (1-3)
        
    Returns:
        Escalated conflict dictionary
    """
    escalated = base_conflict.copy()
    
    intensity_map = {
        ConflictIntensity.SUBTLE: ConflictIntensity.MODERATE,
        ConflictIntensity.MODERATE: ConflictIntensity.INTENSE,
        ConflictIntensity.INTENSE: ConflictIntensity.EXPLOSIVE,
        ConflictIntensity.EXPLOSIVE: ConflictIntensity.EXPLOSIVE,
    }
    
    current_intensity = ConflictIntensity(base_conflict["intensity"])
    for _ in range(escalation_level):
        current_intensity = intensity_map.get(current_intensity, current_intensity)
    
    escalated["intensity"] = current_intensity.value
    escalated["description"] = f"{escalated['description']}, escalating tension"
    
    return escalated


def create_conflict_scaffold(spark: str) -> Dict[str, str]:
    """
    Create a conflict-first scaffold from a spark.
    
    Args:
        spark: The initial spark/idea
        
    Returns:
        Dictionary with conflict scaffold
    """
    # Analyze spark for conflict hints
    spark_lower = spark.lower()
    
    # Determine conflict type from spark
    conflict_type = None
    if any(word in spark_lower for word in ["fear", "doubt", "want", "need", "desire"]):
        conflict_type = ConflictType.INTERNAL
    elif any(word in spark_lower for word in ["against", "fight", "battle", "confront"]):
        conflict_type = ConflictType.EXTERNAL
    elif any(word in spark_lower for word in ["choose", "decide", "right", "wrong"]):
        conflict_type = ConflictType.MORAL
    elif any(word in spark_lower for word in ["betrayal", "argument", "estranged", "relationship"]):
        conflict_type = ConflictType.INTERPERSONAL
    
    # Generate conflict
    use_unexpected = random.random() < 0.3  # 30% chance of unexpected
    conflict = generate_conflict(
        conflict_type=conflict_type,
        use_unexpected=use_unexpected
    )
    
    return {
        "spark": spark,
        "conflict": conflict,
        "philosophy": "conflict-first",
    }

