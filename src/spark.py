"""
Spark extraction and analysis for flash fiction generation.
"""
import re
from typing import Dict, List, Optional, Union
from pathlib import Path


def detect_mood(text: str) -> List[str]:
    """
    Detects the mood present in a given text.
    
    Args:
        text: The input text.
        
    Returns:
        A list of moods detected in the text.
    """
    mood_words = {
        "dark": ["dark", "shadow", "gloom", "dusk", "night"],
        "bright": ["bright", "light", "sunny", "radiant", "glowing"],
        "melancholic": ["sad", "lonely", "empty", "abandoned", "forlorn"],
        "urgent": ["storm", "wind", "chaos", "turbulent", "fierce"],
        "peaceful": ["calm", "serene", "still", "quiet", "tranquil"],
    }
    
    detected_moods = []
    text_lower = text.lower()
    for mood, keywords in mood_words.items():
        if any(keyword in text_lower for keyword in keywords):
            detected_moods.append(mood)
    
    return detected_moods


def extract_visual_elements(description: str) -> Dict[str, List[str]]:
    """
    Extract visual elements from a description (for image-based sparks).
    
    Args:
        description: Description of an image or scene
        
    Returns:
        Dictionary with visual elements categorized
    """
    elements = {
        "objects": [],
        "colors": [],
        "mood": [],
        "setting": [],
        "actions": [],
    }
    
    # Color words
    colors = ["red", "blue", "green", "yellow", "black", "white", "gray", "grey",
              "orange", "purple", "pink", "brown", "crimson", "azure", "emerald"]
    for color in colors:
        if color in description.lower():
            elements["colors"].append(color)
    
    # Common mood indicators
    desc_lower = description.lower()
    elements["mood"] = detect_mood(desc_lower)
    
    # Extract objects (simple heuristic: nouns)
    # This is a simplified version - could be enhanced with NLP
    common_objects = ["candle", "storm", "window", "door", "tree", "book", "letter",
                      "photo", "mirror", "key", "lock", "chain", "rope", "knife"]
    for obj in common_objects:
        if obj in desc_lower:
            elements["objects"].append(obj)
    
    # Extract setting indicators
    settings = ["room", "house", "street", "forest", "beach", "city", "countryside",
                "mountain", "valley", "desert", "ocean", "river", "bridge"]
    for setting in settings:
        if setting in desc_lower:
            elements["setting"].append(setting)
    
    # Extract action words
    actions = ["flickers", "blows", "falls", "rises", "breaks", "opens", "closes",
               "runs", "walks", "stands", "sits", "looks", "watches", "waits"]
    for action in actions:
        if action in desc_lower:
            elements["actions"].append(action)
    
    return elements


def parse_line_for_tone(line: str) -> Dict[str, str]:
    """
    Parse a line of text to extract emotional tone and narrative direction.
    
    Args:
        line: A line of text (potential spark)
        
    Returns:
        Dictionary with tone and direction analysis
    """
    line_lower = line.lower()
    
    # Emotional tone indicators
    tones = {
        "melancholic": ["sad", "lonely", "empty", "lost", "abandoned", "forgotten"],
        "urgent": ["suddenly", "now", "must", "need", "hurry", "quick"],
        "mysterious": ["unknown", "secret", "hidden", "strange", "unusual", "odd"],
        "nostalgic": ["remember", "once", "used to", "long ago", "past"],
        "hopeful": ["hope", "light", "new", "beginning", "dawn", "promise"],
        "dark": ["dark", "shadow", "night", "black", "death", "end"],
    }
    
    detected_tone = "neutral"
    for tone, keywords in tones.items():
        for keyword in keywords:
            if keyword in line_lower:
                detected_tone = tone
                break
        if detected_tone != "neutral":
            break
    
    # Narrative direction
    direction = "forward"  # default
    if any(word in line_lower for word in ["remember", "recall", "once", "used to"]):
        direction = "backward"  # flashback
    elif any(word in line_lower for word in ["will", "shall", "future", "tomorrow"]):
        direction = "forward"  # future
    elif "?" in line:
        direction = "question"  # inquiry
    
    # Extract key concepts
    # Simple: extract important words (not articles, prepositions, etc.)
    stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
    words = [w for w in re.findall(r'\b\w+\b', line_lower) if w not in stop_words]
    key_concepts = words[:5]  # Top 5 concepts
    
    return {
        "tone": detected_tone,
        "direction": direction,
        "key_concepts": key_concepts,
        "original_line": line,
    }


def expand_concept(concept: str) -> Dict[str, str]:
    """
    Expand a seed concept into a richer spark.
    
    Args:
        concept: A simple concept or idea
        
    Returns:
        Expanded spark with details
    """
    concept_lower = concept.lower()
    
    # Extract potential elements
    visual_elements = extract_visual_elements(concept)
    line_analysis = parse_line_for_tone(concept)
    
    # Build expanded spark
    expanded = {
        "original": concept,
        "visual_elements": visual_elements,
        "tone": line_analysis["tone"],
        "direction": line_analysis["direction"],
        "key_concepts": line_analysis["key_concepts"],
        "potential_conflicts": [],
    }
    
    # Suggest potential conflicts based on concept
    if "storm" in concept_lower or "wind" in concept_lower:
        expanded["potential_conflicts"].append("environmental - character vs. nature")
    if "memory" in concept_lower or "remember" in concept_lower:
        expanded["potential_conflicts"].append("internal - character vs. past")
    if "choice" in concept_lower or "decide" in concept_lower:
        expanded["potential_conflicts"].append("moral - ethical dilemma")
    
    return expanded


def capture_spark(idea: Union[str, Path, Dict]) -> Dict[str, str]:
    """
    Capture and analyze a spark from various input types.
    
    Args:
        idea: Can be:
            - str: A line, concept, or description
            - Path: Path to an image file (future: image analysis)
            - Dict: Already processed spark data
            
    Returns:
        Dictionary with captured spark data
    """
    if isinstance(idea, dict):
        # Already processed
        return idea
    
    if isinstance(idea, Path):
        # Image file (placeholder for future image processing)
        # For now, treat as string description
        try:
            idea = str(idea)
        except (OSError, IOError) as e:
            print(f"Error reading file: {e}")
            return {"spark": str(idea), "type": "error"}
    
    if isinstance(idea, str):
        # Analyze the string
        # Check if it looks like an image description
        if any(word in idea.lower() for word in ["image", "photo", "picture", "see", "shows"]):
            visual_elements = extract_visual_elements(idea)
            return {
                "spark": idea,
                "type": "image_description",
                "visual_elements": visual_elements,
            }
        else:
            # Treat as line or concept
            line_analysis = parse_line_for_tone(idea)
            expanded = expand_concept(idea)
            return {
                "spark": idea,
                "type": "line_or_concept",
                **expanded,
            }
    
    # Fallback
    return {"spark": str(idea), "type": "unknown"}

