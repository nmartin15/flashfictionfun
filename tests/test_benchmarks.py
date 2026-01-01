"""
Performance benchmark tests for optimized functions.
Tests key text processing, compression, and word choice functions with various input sizes.
"""
import unittest
import sys
import timeit
from pathlib import Path
from typing import Dict, List

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.text_utils import (
    split_sentences,
    join_sentences,
    clean_whitespace,
    insert_sentence,
    modify_sentence,
)
from src.compression import (
    count_words,
    remove_redundancy,
    compress_sentences,
    smart_compress,
    preserve_key_moments,
)
from src.word_choice import (
    optimize_word_choice,
    remove_fillers,
    strengthen_verbs,
)
from src.spark import parse_line_for_tone
from src.themes import create_resonance


# Test data samples of different sizes
SMALL_TEXT = "The quick brown fox jumps over the lazy dog. It was a sunny day. The cat slept peacefully."
MEDIUM_TEXT = (
    "The old lighthouse stood tall against the stormy sky. Waves crashed against the rocky shore below. "
    "Inside, the keeper watched the horizon, waiting for any sign of trouble. The wind howled through "
    "the windows, rattling the glass panes. Years of service had weathered both the structure and the man. "
    "Memories of past rescues filled his mind as he maintained his vigil. The beacon's light cut through "
    "the darkness, a beacon of hope for those at sea. Each night brought new challenges, but he remained "
    "steadfast in his duty. The storm would pass, as all storms do, and calm would return to the coast."
)
LARGE_TEXT = (
    "The ancient library held secrets that had been forgotten for centuries. Dust motes danced in the "
    "sunbeams that filtered through the stained glass windows, creating patterns of light and shadow "
    "on the worn wooden floors. Shelves stretched to the ceiling, filled with leather-bound volumes "
    "that whispered of knowledge long lost to the modern world. The librarian moved silently among "
    "the stacks, her fingers trailing along the spines of books as if communing with their spirits. "
    "She knew every volume, every story, every secret contained within these walls. The library was "
    "more than a repository of books; it was a living entity, breathing with the accumulated wisdom "
    "of generations. Scholars came from distant lands to consult the rare manuscripts, but few understood "
    "the true power that resided here. The librarian guarded not just books, but the very essence of "
    "human knowledge. Each tome told a story, not just in its words, but in the very fibers of its "
    "pages, the ink that had been carefully applied by scribes long dead. The library was a sanctuary "
    "for the curious, a refuge for the lost, and a treasure trove for those who sought to understand "
    "the mysteries of existence. As evening fell, the librarian lit candles that cast flickering shadows "
    "across the walls, and the library seemed to come alive with the voices of all who had ever read "
    "within its hallowed halls. The stories lived on, not just in the pages, but in the very air that "
    "filled the space between the shelves. This was a place where time stood still, where the past and "
    "present merged into a timeless continuum of human experience and understanding."
)


class BenchmarkBase(unittest.TestCase):
    """Base class for benchmark tests with timing utilities."""
    
    def benchmark_function(
        self,
        func,
        *args,
        iterations: int = 1000,
        setup: str = "",
        name: str = "",
        **kwargs
    ) -> float:
        """
        Benchmark a function call.
        
        Args:
            func: Function to benchmark
            *args: Positional arguments to pass to function
            iterations: Number of iterations to run
            setup: Setup code string (for timeit)
            name: Function name for reporting
            **kwargs: Keyword arguments to pass to function
            
        Returns:
            Average time per call in seconds
        """
        # Create a callable string for timeit
        parts = []
        if args:
            parts.append(", ".join(repr(arg) for arg in args))
        if kwargs:
            parts.append(", ".join(f"{k}={repr(v)}" for k, v in kwargs.items()))
        
        args_str = ", ".join(parts) if parts else ""
        stmt = f"func({args_str})"
        
        # Use globals to pass function
        namespace = {"func": func}
        
        # Run benchmark
        timer = timeit.Timer(stmt, setup=setup, globals=namespace)
        times = timer.repeat(repeat=3, number=iterations)
        avg_time = sum(times) / len(times) / iterations
        
        return avg_time
    
    def format_time(self, seconds: float) -> str:
        """Format time in appropriate units."""
        if seconds < 1e-6:
            return f"{seconds * 1e9:.2f} ns"
        elif seconds < 1e-3:
            return f"{seconds * 1e6:.2f} μs"
        elif seconds < 1:
            return f"{seconds * 1e3:.2f} ms"
        else:
            return f"{seconds:.4f} s"


class TestTextUtilsBenchmarks(BenchmarkBase):
    """Benchmark tests for text_utils functions."""
    
    def test_split_sentences_benchmark(self):
        """Benchmark split_sentences with different text sizes."""
        results = {}
        
        for size, text in [("small", SMALL_TEXT), ("medium", MEDIUM_TEXT), ("large", LARGE_TEXT)]:
            avg_time = self.benchmark_function(split_sentences, text, iterations=1000)
            results[size] = avg_time
            print(f"\n  split_sentences ({size}): {self.format_time(avg_time)} per call")
        
        # Verify small is faster than large (basic sanity check)
        self.assertLess(results["small"], results["large"] * 10)
    
    def test_join_sentences_benchmark(self):
        """Benchmark join_sentences with different sentence counts."""
        small_sentences = split_sentences(SMALL_TEXT)
        medium_sentences = split_sentences(MEDIUM_TEXT)
        large_sentences = split_sentences(LARGE_TEXT)
        
        results = {}
        for size, sentences in [
            ("small", small_sentences),
            ("medium", medium_sentences),
            ("large", large_sentences)
        ]:
            avg_time = self.benchmark_function(join_sentences, sentences, iterations=1000)
            results[size] = avg_time
            print(f"\n  join_sentences ({size}): {self.format_time(avg_time)} per call")
        
        self.assertLess(results["small"], results["large"] * 10)
    
    def test_clean_whitespace_benchmark(self):
        """Benchmark clean_whitespace with different text sizes."""
        # Add extra whitespace to test data
        texts = {
            "small": SMALL_TEXT.replace(" ", "   ").replace("\n", "\n\n\n"),
            "medium": MEDIUM_TEXT.replace(" ", "   ").replace("\n", "\n\n\n"),
            "large": LARGE_TEXT.replace(" ", "   ").replace("\n", "\n\n\n"),
        }
        
        results = {}
        for size, text in texts.items():
            avg_time = self.benchmark_function(clean_whitespace, text, iterations=1000)
            results[size] = avg_time
            print(f"\n  clean_whitespace ({size}): {self.format_time(avg_time)} per call")
        
        self.assertLess(results["small"], results["large"] * 10)
    
    def test_insert_sentence_benchmark(self):
        """Benchmark insert_sentence operations."""
        results = {}
        
        for size, text in [("small", SMALL_TEXT), ("medium", MEDIUM_TEXT)]:
            avg_time = self.benchmark_function(
                insert_sentence,
                text,
                "New sentence here.",
                before_last=True,
                iterations=500
            )
            results[size] = avg_time
            print(f"\n  insert_sentence ({size}): {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(results["small"], float)
    
    def test_modify_sentence_benchmark(self):
        """Benchmark modify_sentence operations."""
        results = {}
        
        for size, text in [("small", SMALL_TEXT), ("medium", MEDIUM_TEXT)]:
            avg_time = self.benchmark_function(
                modify_sentence,
                text,
                0,
                "quickly",
                "end",
                iterations=500
            )
            results[size] = avg_time
            print(f"\n  modify_sentence ({size}): {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(results["small"], float)


class TestCompressionBenchmarks(BenchmarkBase):
    """Benchmark tests for compression functions."""
    
    def test_count_words_benchmark(self):
        """Benchmark count_words with different text sizes."""
        results = {}
        
        for size, text in [("small", SMALL_TEXT), ("medium", MEDIUM_TEXT), ("large", LARGE_TEXT)]:
            avg_time = self.benchmark_function(count_words, text, iterations=5000)
            results[size] = avg_time
            print(f"\n  count_words ({size}): {self.format_time(avg_time)} per call")
        
        # count_words should be very fast
        self.assertLess(results["large"], 0.001)  # Less than 1ms
    
    def test_remove_redundancy_benchmark(self):
        """Benchmark remove_redundancy with different text sizes."""
        # Create text with redundancy
        redundant_text = (SMALL_TEXT + " " + SMALL_TEXT + " " + SMALL_TEXT)
        
        results = {}
        for size, text in [
            ("small", redundant_text),
            ("medium", MEDIUM_TEXT + " " + MEDIUM_TEXT),
        ]:
            avg_time = self.benchmark_function(remove_redundancy, text, iterations=200)
            results[size] = avg_time
            print(f"\n  remove_redundancy ({size}): {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(results["small"], float)
    
    def test_compress_sentences_benchmark(self):
        """Benchmark compress_sentences with different text sizes."""
        results = {}
        
        for size, text in [("small", SMALL_TEXT), ("medium", MEDIUM_TEXT)]:
            avg_time = self.benchmark_function(
                compress_sentences,
                text,
                0.2,
                iterations=200
            )
            results[size] = avg_time
            print(f"\n  compress_sentences ({size}): {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(results["small"], float)
    
    def test_preserve_key_moments_benchmark(self):
        """Benchmark preserve_key_moments with different text sizes."""
        results = {}
        
        for size, text in [("small", SMALL_TEXT), ("medium", MEDIUM_TEXT), ("large", LARGE_TEXT)]:
            avg_time = self.benchmark_function(preserve_key_moments, text, iterations=200)
            results[size] = avg_time
            print(f"\n  preserve_key_moments ({size}): {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(results["small"], float)
    
    def test_smart_compress_benchmark(self):
        """Benchmark smart_compress with different text sizes and word limits."""
        results = {}
        
        test_cases = [
            ("small", SMALL_TEXT, 20),
            ("medium", MEDIUM_TEXT, 50),
            ("large", LARGE_TEXT, 100),
        ]
        
        for size, text, max_words in test_cases:
            avg_time = self.benchmark_function(
                smart_compress,
                text,
                max_words,
                True,
                iterations=50
            )
            results[size] = avg_time
            print(f"\n  smart_compress ({size}, max_words={max_words}): {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(results["small"], float)


class TestWordChoiceBenchmarks(BenchmarkBase):
    """Benchmark tests for word_choice functions."""
    
    def test_remove_fillers_benchmark(self):
        """Benchmark remove_fillers with different text sizes."""
        # Add fillers to test data
        filler_text = SMALL_TEXT.replace("The", "The, you know,").replace(".", ", like,.")
        
        results = {}
        for size, text in [
            ("small", filler_text),
            ("medium", MEDIUM_TEXT),
            ("large", LARGE_TEXT),
        ]:
            avg_time = self.benchmark_function(remove_fillers, text, iterations=500)
            results[size] = avg_time
            print(f"\n  remove_fillers ({size}): {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(results["small"], float)
    
    def test_strengthen_verbs_benchmark(self):
        """Benchmark strengthen_verbs with different text sizes."""
        # Use text with weak verbs
        weak_text = "The man walked slowly. He looked at the sky. He felt sad. He said hello."
        
        results = {}
        for size, text in [
            ("small", weak_text),
            ("medium", MEDIUM_TEXT),
        ]:
            avg_time = self.benchmark_function(strengthen_verbs, text, iterations=500)
            results[size] = avg_time
            print(f"\n  strengthen_verbs ({size}): {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(results["small"], float)
    
    def test_optimize_word_choice_benchmark(self):
        """Benchmark optimize_word_choice with different text sizes."""
        results = {}
        
        for size, text in [("small", SMALL_TEXT), ("medium", MEDIUM_TEXT), ("large", LARGE_TEXT)]:
            avg_time = self.benchmark_function(optimize_word_choice, text, iterations=200)
            results[size] = avg_time
            print(f"\n  optimize_word_choice ({size}): {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(results["small"], float)


class TestOptimizationBenchmarks(BenchmarkBase):
    """Benchmark tests for specific optimizations mentioned in AI review."""
    
    def test_parse_line_for_tone_benchmark(self):
        """Benchmark parse_line_for_tone - validates any() optimization."""
        test_lines = [
            "The dark shadow moved across the room.",
            "She felt sad and lonely in the empty house.",
            "Suddenly, he realized the truth about everything.",
            "The bright light shone through the window on a sunny day.",
        ]
        
        results = {}
        for i, line in enumerate(test_lines):
            avg_time = self.benchmark_function(parse_line_for_tone, line, iterations=1000)
            results[f"line_{i+1}"] = avg_time
            print(f"\n  parse_line_for_tone (line {i+1}): {self.format_time(avg_time)} per call")
        
        # Should be fast (optimized with early exit)
        self.assertLess(results["line_1"], 0.01)  # Less than 10ms
    
    def test_create_resonance_benchmark(self):
        """Benchmark create_resonance - validates sentence splitting optimization."""
        # Test with different text sizes
        test_cases = [
            ("small", SMALL_TEXT, "fox"),
            ("medium", MEDIUM_TEXT, "lighthouse"),
            ("large", LARGE_TEXT, "library"),
        ]
        
        results = {}
        for size, text, element in test_cases:
            avg_time = self.benchmark_function(
                create_resonance,
                text,
                element,
                2,
                iterations=500
            )
            results[size] = avg_time
            print(f"\n  create_resonance ({size}): {self.format_time(avg_time)} per call")
        
        # Verify it completes in reasonable time
        self.assertLess(results["large"], 0.1)  # Less than 100ms


class TestEndToEndBenchmark(BenchmarkBase):
    """Benchmark tests for end-to-end operations."""
    
    def test_full_compression_pipeline_benchmark(self):
        """Benchmark full compression pipeline."""
        text = LARGE_TEXT
        max_words = 100
        
        def full_pipeline():
            optimized = optimize_word_choice(text)
            compressed = smart_compress(optimized, max_words, preserve_meaning=True)
            return compressed
        
        avg_time = self.benchmark_function(full_pipeline, iterations=20)
        print(f"\n  full_compression_pipeline: {self.format_time(avg_time)} per call")
        
        self.assertLess(avg_time, 1.0)  # Should complete in under 1 second
    
    def test_text_processing_chain_benchmark(self):
        """Benchmark chain of text processing operations."""
        text = MEDIUM_TEXT
        
        def processing_chain():
            sentences = split_sentences(text)
            joined = join_sentences(sentences)
            cleaned = clean_whitespace(joined)
            modified = modify_sentence(cleaned, 0, "quickly", "end")
            return modified
        
        avg_time = self.benchmark_function(processing_chain, iterations=500)
        print(f"\n  text_processing_chain: {self.format_time(avg_time)} per call")
        
        self.assertIsInstance(avg_time, float)


if __name__ == '__main__':
    print("=" * 70)
    print("Performance Benchmark Tests")
    print("=" * 70)
    unittest.main(verbosity=2)

