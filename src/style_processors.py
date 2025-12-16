"""
Style-specific processing rules and structural templates.
Each style defines how text is generated, compressed, and polished.
"""
from typing import Dict, Optional, Callable, List
import random
from .text_utils import split_sentences, join_sentences
from .compression import smart_compress, count_words
from .word_choice import optimize_word_choice, remove_fillers


class StyleProcessor:
    """Template block for style-specific processing rules."""
    
    def __init__(
        self,
        name: str,
        description: str,
        category: str,
        # Generation rules
        outline_template: Optional[Callable] = None,
        draft_template: Optional[Callable] = None,
        # Compression rules
        target_words: int = 1000,
        compression_strategy: Optional[Callable] = None,
        preserve_meaning: bool = True,
        # Polishing rules
        polish_strategy: Optional[Callable] = None,
    ):
        self.name = name
        self.description = description
        self.category = category
        self.outline_template = outline_template
        self.draft_template = draft_template
        self.target_words = target_words
        self.compression_strategy = compression_strategy
        self.preserve_meaning = preserve_meaning
        self.polish_strategy = polish_strategy
    
    def process_outline(self, outline: Dict[str, str]) -> Dict[str, str]:
        """Apply style-specific outline transformation."""
        if self.outline_template:
            return self.outline_template(outline)
        return outline
    
    def process_draft(self, draft: str) -> str:
        """Apply style-specific draft transformation."""
        if self.draft_template:
            return self.draft_template(draft)
        return draft
    
    def process_compression(self, draft: str) -> str:
        """
        Apply style-specific compression.
        Every word must earn its spot - strict word count enforcement.
        """
        # First pass: optimize word choice and remove fillers
        draft = optimize_word_choice(draft)
        draft = remove_fillers(draft)
        
        # Apply style-specific compression
        if self.compression_strategy:
            compressed = self.compression_strategy(draft, self.target_words)
        else:
            compressed = smart_compress(draft, self.target_words, self.preserve_meaning)
        
        # Final validation: ensure word count is exact (for strict styles) or under limit
        word_count = count_words(compressed)
        if word_count > self.target_words:
            # Aggressive final compression
            compressed = smart_compress(compressed, self.target_words, preserve_meaning=False)
            word_count = count_words(compressed)
            if word_count > self.target_words:
                # Last resort: truncate to exact word count
                words = compressed.split()
                compressed = ' '.join(words[:self.target_words])
                if compressed and compressed[-1] not in '.!?':
                    compressed += '.'
        
        return compressed
    
    def process_polish(self, text: str, pipeline) -> str:
        """Apply style-specific polishing."""
        if self.polish_strategy:
            return self.polish_strategy(text, pipeline)
        return text


# ============================================================================
# FORM STYLES - Structural Templates
# ============================================================================

def drabble_compression(draft: str, target: int) -> str:
    """
    Exact 100-word compression for drabble. 
    Every word must earn its spot - aggressive compression to exactly 100 words.
    """
    # First, aggressively optimize word choice and remove all fillers
    compressed = optimize_word_choice(draft)
    compressed = remove_fillers(compressed)
    
    # Smart compression preserving meaning
    compressed = smart_compress(compressed, target, preserve_meaning=True)
    
    words = compressed.split()
    word_count = len(words)
    
    if word_count > target:
        # Aggressively compress: remove weak words, compress sentences
        # Keep only essential words that earn their spot
        compressed = smart_compress(compressed, target, preserve_meaning=False)
        words = compressed.split()
        word_count = len(words)
        
        # If still over, truncate to exactly target (preserve meaning as much as possible)
        if word_count > target:
            # Keep first target words, ensure sentence ends properly
            words = words[:target]
            compressed = ' '.join(words)
            # Ensure it ends with punctuation
            if compressed and compressed[-1] not in '.!?':
                # Remove last word if needed to add punctuation
                if len(words) > 1:
                    words = words[:-1]
                    compressed = ' '.join(words) + '.'
                else:
                    compressed += '.'
    
    elif word_count < target:
        # If under target, the draft was too short
        # For drabble, we want exactly 100 words, but better to have 95 meaningful than 100 padded
        # Only expand if significantly under (less than 90% of target)
        if word_count < target * 0.9:
            # Too short - add minimal meaningful content
            compressed += ' The end.'
            words = compressed.split()
            word_count = len(words)
            if word_count > target:
                words = words[:target]
                compressed = ' '.join(words)
        # If between 90-100%, accept it (better than meaningless padding)
    
    # Final validation - must be exactly target words for drabble
    final_words = compressed.split()
    final_count = len(final_words)
    
    if final_count > target:
        # Truncate to exactly target
        final_words = final_words[:target]
        compressed = ' '.join(final_words)
        if compressed and compressed[-1] not in '.!?':
            compressed += '.'
    elif final_count < target:
        # For drabble, we want exactly 100, but better to have 95 meaningful than 100 padded
        # Only pad if we're significantly under (less than 90% of target)
        if final_count < target * 0.9:
            # Too short - pad minimally with one meaningful phrase
            compressed += ' The end.'
            final_words = compressed.split()
            if len(final_words) > target:
                final_words = final_words[:target]
                compressed = ' '.join(final_words)
        # If between 90-100%, accept it (better than meaningless padding)
    
    # Final check - ensure punctuation
    if compressed and compressed[-1] not in '.!?':
        compressed += '.'
    
    return compressed


def epistolary_draft(draft: str) -> str:
    """Convert to letter/diary/message format."""
    sentences = split_sentences(draft)
    
    # Determine format (letter, diary, message)
    format_type = random.choice(["letter", "diary", "message"])
    
    if format_type == "letter":
        letter = "Dear Reader,\n\n"
        letter += ' '.join(sentences)
        letter += "\n\nYours truly"
        return letter
    elif format_type == "diary":
        diary = "Entry:\n\n"
        diary += ' '.join(sentences)
        return diary
    else:  # message
        message = "Message:\n\n"
        message += ' '.join(sentences)
        return message


def dialogue_only_draft(draft: str) -> str:
    """Convert to alternating speaker lines. No narration allowed."""
    sentences = split_sentences(draft)
    dialogue_lines = []
    speakers = ["A", "B"]  # Can be enhanced with character names
    
    for i, sentence in enumerate(sentences):
        speaker = speakers[i % len(speakers)]
        # Remove narration, keep only dialogue-worthy content
        sentence_clean = sentence.replace('"', '').strip()
        dialogue_lines.append(f'{speaker}: "{sentence_clean}"')
    
    return '\n'.join(dialogue_lines)


def list_story_draft(draft: str) -> str:
    """Convert to enumerated items. Each item implies narrative progression."""
    sentences = split_sentences(draft)
    list_items = []
    
    for i, sentence in enumerate(sentences, 1):
        # Ensure each item implies progression
        sentence_clean = sentence.strip()
        if not sentence_clean[0].isdigit():
            list_items.append(f"{i}. {sentence_clean}")
        else:
            list_items.append(sentence_clean)
    
    return '\n'.join(list_items)


def prose_poem_draft(draft: str) -> str:
    """Process with line breaks, rhythm, and imagery emphasis rather than plot."""
    sentences = split_sentences(draft)
    lines = []
    
    for sentence in sentences:
        # Break into poetic lines (shorter, rhythm-focused)
        words = sentence.split()
        line_length = random.randint(4, 8)  # Poetic line length
        
        current_line = []
        for word in words:
            current_line.append(word)
            if len(current_line) >= line_length:
                lines.append(' '.join(current_line))
                current_line = []
        if current_line:
            lines.append(' '.join(current_line))
    
    return '\n'.join(lines)


def prose_poem_compression(draft: str, target: int) -> str:
    """
    Compression that preserves poetic rhythm and line breaks.
    Every word must earn its spot - compress while maintaining rhythm.
    """
    # First optimize word choice
    draft = optimize_word_choice(draft)
    draft = remove_fillers(draft)
    
    # Preserve line structure
    lines = draft.split('\n')
    compressed_lines = []
    
    for line in lines:
        if line.strip():
            words = line.split()
            if len(words) > 10:  # Compress long lines
                compressed = smart_compress(line, 10, preserve_meaning=True)
                compressed_lines.append(compressed)
            else:
                compressed_lines.append(line)
    
    result = '\n'.join(compressed_lines)
    # Final word count check - must be under target
    word_count = count_words(result)
    if word_count > target:
        result = smart_compress(result.replace('\n', ' '), target, preserve_meaning=True)
        word_count = count_words(result)
        if word_count > target:
            # More aggressive compression
            result = smart_compress(result, target, preserve_meaning=False)
            word_count = count_words(result)
            if word_count > target:
                # Truncate to exact target
                words = result.split()
                result = ' '.join(words[:target])
        # Re-break into lines (preserve rhythm)
        words = result.split()
        lines = []
        for i in range(0, len(words), 6):
            lines.append(' '.join(words[i:i+6]))
        result = '\n'.join(lines)
    
    return result


# ============================================================================
# GENRE STYLES - Genre-Specific Processing
# ============================================================================

def horror_outline(outline: Dict[str, str]) -> Dict[str, str]:
    """Build tension escalation and sharp twist at end."""
    # Enhance conflict for horror
    outline["conflict"] = f"Tension builds. {outline.get('conflict', '')}"
    # Ensure resolution is a twist
    outline["resolution"] = f"Suddenly, {outline.get('resolution', 'a sharp twist')}"
    return outline


def horror_polish(text: str, pipeline) -> str:
    """Add tension markers and ensure twist ending."""
    sentences = split_sentences(text)
    if len(sentences) > 0:
        # Add tension to last sentence
        last = sentences[-1]
        if "suddenly" not in last.lower() and "then" not in last.lower():
            sentences[-1] = f"Then, {last.lower()}"
    return join_sentences(sentences)


def romance_outline(outline: Dict[str, str]) -> Dict[str, str]:
    """Structure: setup → connection → disruption → resolution."""
    setup = outline.get("setup", "")
    conflict = outline.get("conflict", "")
    resolution = outline.get("resolution", "")
    
    outline["setup"] = f"{setup} Connection forms."
    outline["conflict"] = f"Disruption: {conflict}"
    outline["resolution"] = f"Resolution: {resolution}"
    
    return outline


def speculative_outline(outline: Dict[str, str]) -> Dict[str, str]:
    """World-building compressed into few sentences, then conflict."""
    setup = outline.get("setup", "")
    # Add world-building compression
    world_elements = ["In this world", "The rules are", "Here"]
    world_intro = random.choice(world_elements)
    outline["setup"] = f"{world_intro}: {setup}"
    return outline


def satirical_polish(text: str, pipeline) -> str:
    """Add irony, exaggeration, and critique embedded in tone."""
    sentences = split_sentences(text)
    polished = []
    
    for sentence in sentences:
        # Add satirical markers occasionally
        if random.random() < 0.3:
            markers = ["Of course,", "Naturally,", "Obviously,"]
            sentence = f"{random.choice(markers)} {sentence.lower()}"
        polished.append(sentence)
    
    return join_sentences(polished)


# ============================================================================
# STYLISTIC APPROACHES - Narrative Techniques
# ============================================================================

def twist_ending_outline(outline: Dict[str, str]) -> Dict[str, str]:
    """Misdirection until final line delivers reversal."""
    # Set up misdirection in setup
    setup = outline.get("setup", "")
    outline["setup"] = f"{setup} Everything seems normal."
    # Ensure resolution is a twist
    resolution = outline.get("resolution", "")
    outline["resolution"] = f"But then, {resolution}"
    return outline


def twist_ending_polish(text: str, pipeline) -> str:
    """Ensure misdirection and final reversal."""
    sentences = split_sentences(text)
    if len(sentences) > 1:
        # Add misdirection markers
        mid_point = len(sentences) // 2
        sentences[mid_point] = f"Or so it seemed. {sentences[mid_point]}"
        # Ensure last sentence is reversal
        last = sentences[-1]
        if "but" not in last.lower() and "however" not in last.lower():
            sentences[-1] = f"But {last.lower()}"
    return join_sentences(sentences)


def implied_narrative_polish(text: str, pipeline) -> str:
    """Create gaps; reader infers missing events."""
    sentences = split_sentences(text)
    polished = []
    
    for i, sentence in enumerate(sentences):
        polished.append(sentence)
        # Add gaps occasionally
        if i < len(sentences) - 1 and random.random() < 0.3:
            polished.append("...")
    
    return join_sentences(polished)


def mood_piece_outline(outline: Dict[str, str]) -> Dict[str, str]:
    """Focus on sensory detail and atmosphere; minimal plot."""
    setup = outline.get("setup", "")
    # Emphasize atmosphere over plot
    outline["setup"] = f"Atmosphere: {setup}"
    # Minimize conflict
    outline["conflict"] = "A shift in mood."
    outline["resolution"] = "The mood lingers."
    return outline


def mood_piece_polish(text: str, pipeline) -> str:
    """Emphasize sensory detail and atmosphere."""
    # Already handled by include_sensory=True, but enhance
    sentences = split_sentences(text)
    enhanced = []
    
    sensory_words = ["felt", "saw", "heard", "smelled", "tasted", "sensed"]
    for sentence in sentences:
        enhanced.append(sentence)
        if random.random() < 0.2:
            sense = random.choice(sensory_words)
            enhanced.append(f"One {sense} it.")
    
    return join_sentences(enhanced)


def object_centered_outline(outline: Dict[str, str]) -> Dict[str, str]:
    """Transform to center on object; description drives implied story."""
    setup = outline.get("setup", "")
    if "object" not in setup.lower() and "thing" not in setup.lower():
        outline["setup"] = f"The object: {setup}"
    # Make conflict object-related
    outline["conflict"] = f"The object {outline.get('conflict', 'demands attention')}"
    return outline


def object_centered_polish(text: str, pipeline) -> str:
    """Ensure object is central; description drives story."""
    sentences = split_sentences(text)
    # Ensure object appears in multiple sentences
    object_refs = ["the object", "it", "this thing", "the item"]
    enhanced = []
    
    for sentence in sentences:
        enhanced.append(sentence)
        if random.random() < 0.2 and len(enhanced) < len(sentences):
            ref = random.choice(object_refs)
            enhanced.append(f"{ref.capitalize()} remains.")
    
    return join_sentences(enhanced)


def second_person_polish(text: str, pipeline) -> str:
    """Ensure consistent 'you' narration; immersive and directive."""
    # Convert to second person
    text = text.replace(" he ", " you ")
    text = text.replace(" she ", " you ")
    text = text.replace(" they ", " you ")
    text = text.replace(" I ", " you ")
    text = text.replace(" He ", " You ")
    text = text.replace(" She ", " You ")
    text = text.replace(" They ", " You ")
    text = text.replace(" I ", " You ")
    text = text.replace(" his ", " your ")
    text = text.replace(" her ", " your ")
    text = text.replace(" their ", " your ")
    text = text.replace(" His ", " Your ")
    text = text.replace(" Her ", " Your ")
    text = text.replace(" Their ", " Your ")
    return text


def minimalist_compression(draft: str, target: int) -> str:
    """
    Stripped prose: short sentences, no adjectives.
    Every word must earn its spot - maximum compression.
    """
    # Aggressive compression - remove all unnecessary words
    compressed = optimize_word_choice(draft)
    compressed = remove_fillers(compressed)
    
    # Remove adjectives and intensifiers
    import re
    compressed = re.sub(r'\b(very|really|quite|pretty|rather|somewhat|extremely|incredibly|quite|rather|somewhat)\s+', '', compressed, flags=re.IGNORECASE)
    compressed = re.sub(r'\b(beautiful|ugly|nice|good|bad|big|small|large|tiny)\s+', '', compressed, flags=re.IGNORECASE)
    
    # Break into short sentences (max 8 words each)
    sentences = split_sentences(compressed)
    short_sentences = []
    
    for sentence in sentences:
        words = sentence.split()
        if len(words) > 8:
            # Break into shorter sentences
            mid = len(words) // 2
            short_sentences.append(' '.join(words[:mid]))
            if mid < len(words):
                short_sentences.append(' '.join(words[mid:]))
        else:
            short_sentences.append(sentence)
    
    result = join_sentences(short_sentences)
    
    # Aggressive compression to target
    if count_words(result) > target:
        result = smart_compress(result, target, preserve_meaning=False)
        word_count = count_words(result)
        if word_count > target:
            # Truncate to exact target
            words = result.split()
            result = ' '.join(words[:target])
            if result and result[-1] not in '.!?':
                result += '.'
    
    return result


def minimalist_polish(text: str, pipeline) -> str:
    """Ensure short sentences, no adjectives, stripped prose."""
    sentences = split_sentences(text)
    polished = []
    
    for sentence in sentences:
        # Remove adjectives
        import re
        sentence = re.sub(r'\b(very|really|quite|pretty|rather|somewhat)\s+', '', sentence, flags=re.IGNORECASE)
        # Ensure short
        words = sentence.split()
        if len(words) > 10:
            mid = len(words) // 2
            polished.append(' '.join(words[:mid]))
            polished.append(' '.join(words[mid:]))
        else:
            polished.append(sentence)
    
    return join_sentences(polished)


def maximalist_polish(text: str, pipeline) -> str:
    """Dense imagery: long sentences, layered detail."""
    sentences = split_sentences(text)
    enhanced = []
    
    for sentence in sentences:
        # Add layered detail
        words = sentence.split()
        if len(words) < 15:
            # Expand with detail
            detail_markers = ["which", "that", ",", "and", "with"]
            if random.random() < 0.5:
                sentence = f"{sentence}, layered with detail"
        enhanced.append(sentence)
    
    # Combine short sentences into longer ones
    result = []
    current = []
    for sentence in enhanced:
        words = sentence.split()
        if len(words) < 8 and current:
            current.append(sentence.lower())
        else:
            if current:
                result.append(', '.join(current))
                current = []
            result.append(sentence)
    if current:
        result.append(', '.join(current))
    
    return join_sentences(result)


def fragmentary_draft(draft: str) -> str:
    """Non-linear, fragmented structure."""
    sentences = split_sentences(draft)
    fragments = []
    
    for sentence in sentences:
        words = sentence.split()
        if len(words) > 8:
            # Break into fragments
            mid = len(words) // 2
            fragments.append(' '.join(words[:mid]) + '...')
            fragments.append('...' + ' '.join(words[mid:]))
        else:
            fragments.append(sentence)
    
    return '\n\n'.join(fragments)


def twitterature_draft(draft: str) -> str:
    """Social media format: tweet-sized chunks."""
    sentences = split_sentences(draft)
    lines = []
    
    for sentence in sentences:
        if len(sentence) > 280:
            # Break into tweet-sized chunks
            words = sentence.split()
            chunk = []
            current_length = 0
            
            for word in words:
                if current_length + len(word) + 1 > 280:
                    lines.append(' '.join(chunk))
                    chunk = [word]
                    current_length = len(word)
                else:
                    chunk.append(word)
                    current_length += len(word) + 1
            if chunk:
                lines.append(' '.join(chunk))
        else:
            lines.append(sentence)
    
    return '\n'.join(lines)


def stream_consciousness_polish(text: str, pipeline) -> str:
    """Interior monologue flow with thought markers."""
    sentences = split_sentences(text)
    polished = []
    
    for sentence in sentences:
        polished.append(sentence)
        # Add interior thought markers
        if random.random() < 0.3:
            thoughts = ["(or was it?)", "(maybe)", "(no, wait)", "(I think)"]
            polished.append(random.choice(thoughts))
    
    return join_sentences(polished)
