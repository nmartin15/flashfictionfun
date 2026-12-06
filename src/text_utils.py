"""
Shared text processing utilities to avoid code duplication (DRY principle).
"""
import re
from typing import List, Optional


def split_sentences(text: str, preserve_punctuation: bool = False) -> List[str]:
    """
    Split text into sentences consistently across modules.
    
    Args:
        text: Text to split
        preserve_punctuation: If True, use regex to preserve punctuation marks
        
    Returns:
        List of sentences (stripped)
    """
    if preserve_punctuation:
        # Split on sentence endings but preserve punctuation
        parts = re.split(r'([.!?]+)', text)
        sentences = []
        for i in range(0, len(parts), 2):
            if i < len(parts):
                sentence = parts[i].strip()
                if sentence:
                    # Add punctuation back if next part exists
                    if i + 1 < len(parts):
                        sentence += parts[i + 1]
                    sentences.append(sentence)
        return sentences
    else:
        # Simple split on periods
        return [s.strip() for s in text.split('.') if s.strip()]


def join_sentences(sentences: List[str], separator: str = '. ') -> str:
    """
    Join sentences back together with proper formatting.
    
    Args:
        sentences: List of sentences to join
        separator: Separator to use between sentences
        
    Returns:
        Joined text
    """
    # Filter empty sentences
    sentences = [s for s in sentences if s.strip()]
    if not sentences:
        return ""
    
    result = separator.join(sentences)
    
    # Ensure proper ending punctuation
    if result and not result[-1] in '.!?':
        result += '.'
    
    return result


def remove_em_dashes(text: str) -> str:
    """Replace em dashes with commas. Paragraph breaks stay intact."""
    if not text:
        return text
    text = text.replace("\u2014", ", ")
    text = re.sub(r"[^\S\n]*,[^\S\n]*", ", ", text)
    text = re.sub(r"(?:,\s*){2,}", ", ", text)
    text = re.sub(r"([.!?])\s*,\s*", r"\1 ", text)
    text = re.sub(r"[^\S\n]{2,}", " ", text)
    return text.strip()


def clean_whitespace(text: str) -> str:
    """
    Clean up extra whitespace in text.
    
    Args:
        text: Text to clean
        
    Returns:
        Text with normalized whitespace
    """
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def insert_sentence(
    text: str,
    new_sentence: str,
    position: Optional[int] = None,
    after_sentence: Optional[int] = None,
    before_last: bool = False
) -> str:
    """
    Insert a sentence into text at a specific position.
    
    Args:
        text: Original text
        new_sentence: Sentence to insert
        position: Insert at this sentence index (0-based)
        after_sentence: Insert after this sentence index
        before_last: Insert before the last sentence
        
    Returns:
        Text with sentence inserted
    """
    sentences = split_sentences(text)
    
    if before_last:
        if len(sentences) > 0:
            sentences.insert(-1, new_sentence.strip())
    elif position is not None:
        sentences.insert(position, new_sentence.strip())
    elif after_sentence is not None:
        sentences.insert(after_sentence + 1, new_sentence.strip())
    else:
        # Default: append
        sentences.append(new_sentence.strip())
    
    return join_sentences(sentences)


def modify_sentence(
    text: str,
    sentence_index: int,
    modifier: str,
    position: str = "end"  # "start", "end", "middle"
) -> str:
    """
    Modify a specific sentence in text.
    
    Args:
        text: Original text
        sentence_index: Index of sentence to modify (0-based)
        modifier: Text to add to sentence
        position: Where to add modifier ("start", "end", "middle")
        
    Returns:
        Text with modified sentence
    """
    sentences = split_sentences(text)
    
    if 0 <= sentence_index < len(sentences):
        sentence = sentences[sentence_index].strip()
        
        if position == "start":
            sentence = f"{modifier} {sentence}"
        elif position == "end":
            sentence = f"{sentence} {modifier}"
        else:  # middle
            words = sentence.split()
            if len(words) > 2:
                mid = len(words) // 2
                sentence = ' '.join(words[:mid]) + f" {modifier} " + ' '.join(words[mid:])
        
        sentences[sentence_index] = sentence
    
    return join_sentences(sentences)


def format_template(template: str, defaults: dict, **kwargs) -> str:
    """
    Format a template string with provided values, using defaults for missing keys.
    
    Args:
        template: Template string with {placeholders}. Placeholders should be alphanumeric.
        defaults: Dictionary of default values
        **kwargs: Override values
        
    Returns:
        Formatted string. Returns the template string as is if a non-KeyError occurs, with a message printed to console.
    """
    # Merge defaults with overrides
    values = {**defaults, **kwargs}
    
    # Fill template, using defaults for any missing keys
    try:
        return template.format(**values)
    except KeyError:
        # If key missing, use default or placeholder
        for key in re.findall(r'\{(\w+)\}', template):
            if key not in values:
                values[key] = defaults.get(key, f"[{key}]")
        return template.format(**values)
    except Exception as e:
        print(f"Error formatting template: {e}")
        return template


def truncate_to_word_count(text: str, max_words: int) -> str:
    """
    Truncate text to at most max_words, preferring a sentence boundary.
    """
    words = text.split()
    if len(words) <= max_words:
        return text

    truncated = " ".join(words[:max_words])
    # Prefer ending on a full sentence within the last ~40 words
    window_start = max(0, max_words - 40)
    best_end = -1
    for i in range(max_words - 1, window_start - 1, -1):
        token = words[i]
        if token.endswith((".", "!", "?")) or token.endswith(('."', ".'", '!"', "?'")):
            best_end = i
            break
    if best_end >= window_start:
        truncated = " ".join(words[: best_end + 1])
    elif truncated and truncated[-1] not in ".!?\"'":
        truncated += "."

    return truncated

