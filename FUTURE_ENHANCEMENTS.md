# Future Enhancements

This document tracks optional enhancements and improvements identified during code review that are not critical but would improve the codebase.

## 🔧 Optional Enhancements

### 1. Production Error Tracking

**Priority:** Medium  
**Category:** Error Handling  
**Status:** Future Enhancement

**Description:**
Consider integrating a production error tracking service like Sentry or Rollbar for automatic exception capture and tracking in production environments.

**Benefits:**
- Automatic error reporting
- Stack trace analysis
- Error frequency tracking
- Production debugging without manual log inspection

**Implementation:**
```python
# Example integration
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=1.0,
)
```

**Reference:** AI Review Finding - Line 203

---

### 2. NLP Library Integration for Voice Conversion

**Priority:** Medium  
**Category:** Architecture  
**Status:** Future Enhancement

**Description:**
Replace regex-based voice conversion with proper NLP libraries (spaCy or NLTK) for accurate pronoun resolution and voice conversion. This would provide context-aware pronoun replacement.

**Benefits:**
- Accurate pronoun resolution
- Context-aware replacements
- Better grammar preservation
- Handles complex sentence structures

**Current Implementation:**
- Uses regex with word boundaries (`\b`)
- Works for simple cases but may miss context

**Proposed Implementation:**
```python
import spacy

nlp = spacy.load("en_core_web_sm")

def convert_voice_nlp(text: str, target_voice: NarrativeVoice) -> str:
    doc = nlp(text)
    # Use dependency parsing for accurate pronoun replacement
    ...
```

**Reference:** AI Review Finding - Line 1472

---

### 3. Context-Aware Word Replacement

**Priority:** Low  
**Category:** Architecture  
**Status:** Documented as TODO in code

**Description:**
Implement context-aware word replacement in `strengthen_word()` function. Currently uses simple dictionary lookup; would benefit from part-of-speech tagging or dependency parsing.

**Current Status:**
- TODO documented in `src/word_choice.py`
- Function signature includes `context` parameter (unused)
- Returns first alternative from replacement list

**Proposed Implementation:**
```python
def strengthen_word(word: str, context: str = "") -> str:
    """
    Replace weak words with stronger alternatives using context.
    """
    # Use POS tagging to determine word role
    # Use dependency parsing to understand sentence structure
    # Select most appropriate synonym based on context
    ...
```

**Reference:** AI Review Finding - Line 1617

---

### 4. Performance Benchmarking

**Priority:** Low  
**Category:** Performance  
**Status:** Verification Step

**Description:**
Create performance benchmarks for optimized functions to quantify improvements:

- `smart_compress()` - Measure before/after sentence splitting optimization
- `parse_line_for_tone()` - Measure before/after `any()` optimization
- `create_resonance()` - Measure before/after sentence splitting optimization
- `remove_fillers()` - Measure before/after regex compilation

**Implementation:**
```python
import timeit

def benchmark_smart_compress():
    text = " ".join(["word"] * 1000)
    time_before = timeit.timeit(lambda: old_smart_compress(text, 500), number=100)
    time_after = timeit.timeit(lambda: smart_compress(text, 500), number=100)
    improvement = (time_before - time_after) / time_before * 100
    print(f"Performance improvement: {improvement:.2f}%")
```

**Reference:** AI Review Findings - Lines 593, 1088, 1396, 1749

---

### 5. Additional Unit Tests

**Priority:** Low  
**Category:** Testing  
**Status:** Partially Complete

**Description:**
Additional verification tests for edge cases:

- ✅ Backend API filename sanitization (created)
- ✅ Text utils format_template error handling (created)
- ✅ Spark capture_spark error handling (created)
- ✅ Voice conversion edge cases (created)
- ⏳ Format template with invalid specifiers (basic tests created)
- ⏳ Corrupted file handling (basic tests created)

**Reference:** AI Review Findings - Various Testing & Verification sections

---

### 6. API Documentation Generation

**Priority:** Low  
**Category:** Documentation  
**Status:** Future Enhancement

**Description:**
Use tools like Sphinx or FastAPI's built-in OpenAPI/Swagger to automatically generate API documentation from docstrings.

**Benefits:**
- Interactive API documentation
- Automatic updates when code changes
- Better developer experience

**Implementation:**
FastAPI already provides Swagger UI at `/docs`, but could enhance with:
- More detailed response models
- Example requests/responses
- Authentication documentation

**Reference:** AI Review Finding - Line 394

---

## 📊 Enhancement Priority Summary

| Enhancement | Priority | Effort | Impact |
|------------|----------|--------|--------|
| Production Error Tracking | Medium | Low | High |
| NLP Library Integration | Medium | High | High |
| Context-Aware Word Replacement | Low | High | Medium |
| Performance Benchmarking | Low | Medium | Low |
| Additional Unit Tests | Low | Low | Medium |
| API Documentation | Low | Low | Low |

---

## 🎯 Implementation Notes

- All critical fixes from AI review have been completed
- These enhancements are optional and can be implemented incrementally
- Priority should be based on actual usage patterns and user feedback
- Consider performance benchmarks before optimizing further

---

**Last Updated:** 2026-01-01  
**Related:** [AI Review Report](ai-review-2026-01-01T17-23-15.md)

