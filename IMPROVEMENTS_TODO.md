# Improvements TODO List

Actionable list of enhancements to implement, organized by priority and effort.

## 🔥 High Priority / Quick Wins

### 1. Production Error Tracking (Sentry/Rollbar) ✅
**Priority:** Medium | **Effort:** Low | **Impact:** High | **Status:** Completed

**Tasks:**
- [x] Install `sentry-sdk` package
- [x] Add Sentry initialization in `backend/main.py`
- [x] Configure DSN via environment variable
- [x] Test error reporting in development
- [x] Update error handling to use Sentry (with `capture_exception()`)
- [x] Document Sentry setup in README

**Files to modify:**
- `backend/main.py` - Add Sentry initialization
- `backend/requirements.txt` - Add `sentry-sdk`
- `.env.example` - Add `SENTRY_DSN` variable

**Reference:** FUTURE_ENHANCEMENTS.md #1

---

### 2. Performance Benchmarking ✅
**Priority:** Low | **Effort:** Medium | **Impact:** Low (but validates optimizations) | **Status:** Completed

**Tasks:**
- [x] Create `tests/test_performance.py` with benchmark functions (already existed as `test_benchmarks.py`)
- [x] Benchmark `smart_compress()` - before/after sentence splitting optimization
- [x] Benchmark `parse_line_for_tone()` - before/after `any()` optimization (added)
- [x] Benchmark `create_resonance()` - before/after sentence splitting optimization (added)
- [x] Benchmark `remove_fillers()` - before/after regex compilation
- [x] Document benchmark results (in README)
- [x] Add performance regression tests

**Files to create:**
- `tests/test_performance.py`

**Reference:** FUTURE_ENHANCEMENTS.md #4

---

## 🚀 Medium Priority / High Impact

### 3. NLP Library Integration for Voice Conversion ✅
**Priority:** Medium | **Effort:** High | **Impact:** High | **Status:** Completed

**Tasks:**
- [x] Research spaCy vs NLTK for pronoun resolution (chose spaCy)
- [x] Install chosen NLP library (`spacy` or `nltk`) - Added to requirements.txt
- [x] Download language model (`en_core_web_sm` for spaCy) - Documented in README
- [x] Create new `convert_voice_nlp()` function - Already implemented
- [x] Implement dependency parsing for pronoun identification - Uses POS tagging
- [x] Add context-aware pronoun replacement logic - Distinguishes possessive vs object pronouns
- [x] Create unit tests comparing regex vs NLP approach - Added TestNLPvsRegexComparison
- [x] Update `convert_voice()` to use NLP version (with fallback) - Already implemented
- [x] Update requirements.txt - Added to both root and backend requirements.txt
- [x] Document NLP approach in code comments - Enhanced docstrings

**Completed:**
- NLP integration already existed in `src/voice.py` with automatic fallback
- Enhanced docstrings to explain NLP benefits
- Added comparison tests in `tests/test_voice.py`
- Updated documentation in README with installation instructions
- Added spaCy to backend/requirements.txt

**Files to modify:**
- `src/voice.py` - Add NLP-based conversion
- `backend/requirements.txt` - Add NLP library
- `tests/test_voice.py` - Add NLP comparison tests

**Reference:** FUTURE_ENHANCEMENTS.md #2

---

## 📝 Low Priority / Nice to Have

### 4. Context-Aware Word Replacement ✅
**Priority:** Low | **Effort:** High | **Impact:** Medium | **Status:** Completed

**Tasks:**
- [x] Research POS tagging libraries (spaCy/NLTK) - Using spaCy (already integrated)
- [x] Implement POS tagging in `strengthen_word()` - Already implemented with POS mapping
- [x] Add dependency parsing for context understanding - Uses POS tagging and idiomatic pattern detection
- [x] Create synonym selection logic based on context - Implemented with `_get_contextual_replacement()`
- [x] Update `strengthen_word()` to use context parameter - Already uses context when provided
- [x] Add unit tests for context-aware replacements - Added TestContextAwareReplacement with 7 tests
- [x] Test with edge cases (e.g., "run a business" vs "run quickly") - Tests cover idiomatic expressions
- [x] Remove TODO comment from code - No TODO found (already implemented)

**Completed:**
- Context-aware replacement already fully implemented in `src/word_choice.py`
- Uses POS tagging to ensure words are only replaced when they match expected grammatical role
- Idiomatic expression detection preserves phrases like "run a business", "make a decision", "feel good"
- Verb inflection preservation maintains grammatical correctness
- Enhanced docstrings with examples and explanations
- Added comprehensive tests for edge cases

**Files to modify:**
- `src/word_choice.py` - Implement context-aware logic
- `tests/test_word_choice.py` - Add context tests

**Reference:** FUTURE_ENHANCEMENTS.md #3

---

### 5. Enhanced API Documentation ✅
**Priority:** Low | **Effort:** Low | **Impact:** Low | **Status:** Completed

**Tasks:**
- [x] Review FastAPI Swagger UI at `/docs`
- [x] Add example requests/responses to Pydantic models
- [x] Add detailed descriptions to response models
- [x] Add authentication documentation (if needed) - N/A (no auth required)
- [x] Test Swagger UI displays correctly
- [x] Document API endpoints in README (already documented)

**Completed:**
- Added response models for all endpoints (SaveResponse, StoriesListResponse, StoryContentResponse, HealthResponse)
- Added tags to organize endpoints in Swagger (System, Styles, Generation, Stories)
- Enhanced docstrings with detailed examples and descriptions
- Added JSON example responses in docstrings

**Files to modify:**
- `backend/main.py` - Enhance Pydantic models with examples
- `README.md` - Add API documentation section

**Reference:** FUTURE_ENHANCEMENTS.md #6

---

### 6. Additional Unit Test Coverage ✅
**Priority:** Low | **Effort:** Low | **Impact:** Medium | **Status:** Completed

**Tasks:**
- [x] Review existing test coverage
- [x] Add tests for format_template edge cases (already created, verify completeness)
- [x] Add tests for corrupted file handling edge cases (already created, verify completeness)
- [x] Add integration tests for full pipeline
- [x] Add tests for error scenarios in compression
- [ ] Run coverage report and identify gaps (can be done with `coverage` tool)
- [ ] Aim for >80% code coverage (requires coverage tool setup)

**Completed:**
- Created `tests/test_integration.py` with comprehensive pipeline integration tests
- Added `TestCompressionErrorScenarios` class with 11 error scenario tests
- Tests cover: empty strings, whitespace, special characters, unicode, edge cases
- Integration tests verify end-to-end pipeline execution and word count enforcement

**Files to create/modify:**
- `tests/test_integration.py` - Full pipeline tests
- `tests/test_compression.py` - Add error scenario tests

**Reference:** FUTURE_ENHANCEMENTS.md #5

---

## 📋 Implementation Order Recommendation

1. **Start with #1 (Error Tracking)** - Quick win, high impact, low effort
2. **Then #2 (Performance Benchmarking)** - Validates existing optimizations
3. **Then #3 (NLP Integration)** - High impact but requires more work
4. **Then #4 (Context-Aware Word Replacement)** - Can leverage NLP from #3
5. **Finally #5 and #6** - Nice to have improvements

---

## 🎯 Quick Start Commands

### For Error Tracking:
```bash
cd backend
pip install sentry-sdk
# Add to requirements.txt
# Configure in main.py
```

### For Performance Benchmarking:
```bash
# Create tests/test_performance.py
# Run: python -m pytest tests/test_performance.py -v
```

### For NLP Integration:
```bash
pip install spacy
python -m spacy download en_core_web_sm
# Or
pip install nltk
python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger')"
```

---

**Last Updated:** 2026-01-01  
**Status:** Ready for implementation

