"""
Smart compression utilities that preserve meaning while enforcing word limits.
"""
import re
from typing import List, Tuple
from .word_choice import optimize_word_choice, remove_fillers
from .text_utils import split_sentences, join_sentences, clean_whitespace, truncate_to_word_count


def count_words(text: str) -> int:
    """
    Count words in text.

    Args:
        text: The text to count words in.

    Returns:
        The number of words in the text.
    """
    return len(text.split())


def remove_redundancy(text: str) -> str:
    """
    Remove redundant phrases and repetitive information from the text.

    Args:
        text: The text to process.

    Returns:
        The text with redundant phrases removed.
    """
    sentences = split_sentences(text, preserve_punctuation=True)
    compressed_sentences = []
    seen_phrases = set()
    
    for sentence in sentences:
        if not sentence:
            continue
        
        words = sentence.lower().split()
        key_phrase = ' '.join(words[:3]) if len(words) >= 3 else sentence.lower()
        
        if key_phrase not in seen_phrases or len(sentence) > 20:
            compressed_sentences.append(sentence)
            seen_phrases.add(key_phrase)
    
    return join_sentences(compressed_sentences)


def compress_sentences(text: str, target_reduction: float = 0.1) -> str:
    """
    Compress sentences by removing unnecessary words while preserving meaning.

    Args:
        text: The text to compress.
        target_reduction: The target reduction in sentence length.

    Returns:
        The compressed text.
    """
    sentences = split_sentences(text, preserve_punctuation=True)
    compressed = []
    
    for sentence in sentences:
        if not sentence:
            continue
        
        sentence = re.sub(r'\b(very|really|quite|pretty|rather|somewhat)\s+', '', sentence, flags=re.IGNORECASE)
        sentence = re.sub(r'\b(some|certain|various|several|many|few)\s+', '', sentence, flags=re.IGNORECASE)
        sentence = re.sub(r'\bthat\s+(?=\w+\s+is\s+)', '', sentence, flags=re.IGNORECASE)
        compressed.append(sentence)
    
    return join_sentences(compressed)


def preserve_key_moments(text: str, key_indicators: List[str] = None) -> List[Tuple[str, int]]:
    """
    Identify key moments in text that should be preserved during compression.

    Args:
        text: The text to analyze.
        key_indicators: List of words indicating key moments.

    Returns:
        List of tuples containing sentences and their importance scores.
    """
    if key_indicators is None:
        key_indicators = [
            "suddenly", "then", "finally", "but", "however", "although",
            "realized", "understood", "knew", "felt", "saw", "heard"
        ]
    
    sentences = split_sentences(text)
    scored = []
    action_words = {"said", "whispered", "shouted", "ran", "jumped"}
    
    for sentence in sentences:
        if not sentence:
            continue
        
        score = 0
        sentence_lower = sentence.lower()
        
        for indicator in key_indicators:
            if indicator in sentence_lower:
                score += 2
        
        if count_words(sentence) < 10:
            score += 1
        
        if '"' in sentence or any(word in sentence_lower for word in action_words):
            score += 1
        
        scored.append((sentence, score))
    
    return scored


def smart_compress(text: str, max_words: int, preserve_meaning: bool = True) -> str:
    """Compress text to meet word limit while preserving meaning."""
    if count_words(text) <= max_words:
        return text
    
    # Split once and reuse
    sentences = split_sentences(text)
    text = join_sentences(sentences)
    
    compressed = optimize_word_choice(remove_fillers(text))
    compressed = remove_redundancy(compressed)
    
    if count_words(compressed) > max_words:
        reduction = 1 - (max_words / count_words(compressed))
        compressed = compress_sentences(compressed, target_reduction=reduction)
    
    if count_words(compressed) > max_words and preserve_meaning:
        key_moments = preserve_key_moments(compressed)
        key_moments.sort(key=lambda x: x[1], reverse=True)
        important = [sentence for sentence, score in key_moments[:max_words // 10]]
        compressed = join_sentences(important)
        
        if count_words(compressed) > max_words:
            compressed = truncate_to_word_count(compressed, max_words)
    elif count_words(compressed) > max_words:
        compressed = truncate_to_word_count(compressed, max_words)
    
    compressed = clean_whitespace(compressed)
    if compressed and compressed[-1] not in '.!?':
        compressed += '.'
    
    return compressed

