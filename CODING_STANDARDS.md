# Coding Standards - Flash Fiction Pipeline

**Single source of truth for all coding standards, DRY principles, and best practices.**

> 📖 **Reference this document** from other docs instead of repeating definitions.  
> 🔗 Use anchor links: `[DRY Principles](#dry-principles)` or `[Text Processing](#text-processing)`

---

## Core Philosophy

### Every Word Earns Its Spot
**Flash fiction principle applied to code:**
- **Concise over verbose** - Remove unnecessary words, comments, and code
- **Impactful over explanatory** - Code should be self-documenting
- **Essential only** - If it doesn't add value, remove it
- **Tight docstrings** - Brief, focused descriptions only
- **No filler** - Comments must explain "why", not "what"

### DRY (Don't Repeat Yourself) Principles
- **If you see it twice, extract it** - Any pattern used 2+ times should be in a utility module
- **Check `text_utils.py` first** - Before creating new text processing functions  
- **Reuse, don't duplicate** - Use existing modules rather than copying logic
- **Prefer composition over duplication**

### Text Processing

**ALWAYS use `src/text_utils.py` for any text manipulation:**

| ❌ Don't Do | ✅ Do This Instead |
|------------|-------------------|
| `text.split('.')` | `split_sentences(text)` |
| `'. '.join(sentences)` | `join_sentences(sentences)` |
| `re.sub(r'\s+', ' ', text).strip()` | `clean_whitespace(text)` |
| Manual sentence insertion | `insert_sentence(text, new_sentence, position)` |
| Manual sentence modification | `modify_sentence(text, index, modifier)` |
| Manual template formatting | `format_template(template, defaults, **kwargs)` |

**Available functions:**
- `split_sentences(text, preserve_punctuation=False)` - Split text into sentences
- `join_sentences(sentences, separator='. ')` - Join sentences with proper formatting
- `clean_whitespace(text)` - Normalize whitespace
- `insert_sentence(text, new_sentence, position=None, before_last=False)` - Insert sentence
- `modify_sentence(text, sentence_index, modifier, position="end")` - Modify sentence
- `format_template(template, defaults, **kwargs)` - Format with defaults

### Code Duplication Rules

1. **Pattern appears 2+ times?** → Extract to shared utility
2. **Text processing needed?** → Check `text_utils.py` first
3. **Similar logic elsewhere?** → Reuse existing module
4. **Function over 50 lines?** → Break into smaller functions
5. **Module over 300 lines?** → Consider splitting responsibilities

---

## Module Organization

### Structure Principles
- **Single responsibility** - Each module does one thing well
- **Loose coupling** - Modules depend on interfaces, not implementations
- **High cohesion** - Related functionality grouped together
- **Clear naming** - Descriptive names (e.g., `word_choice.py`, not `utils.py`)

### Import Organization

**Always follow this order:**

```python
# 1. Standard library
import re
from typing import Dict, Optional, List

# 2. Third-party
# (add here if needed)

# 3. Local (relative imports)
from .text_utils import split_sentences, clean_whitespace
from .word_choice import optimize_word_choice
```

**Rules:**
- Use relative imports within `src/` (e.g., `from .text_utils import ...`)
- Group imports: standard library, third-party, local
- Keep imports at the top of the file
- One import per line for clarity

### Function Design

- **One thing per function** - Do one thing well
- **Under 50 lines** - Keep functions focused and readable
- **Type hints required** - All parameters and return values
- **Docstrings required** - All public functions need documentation
- **Pure functions preferred** - Easier to test and reason about

---

## Python Best Practices

### Type Hints

**Always use type hints:**

```python
def function(param: str, optional: Optional[int] = None) -> Dict[str, str]:
    """
    Function description.
    
    Args:
        param: Description of parameter
        optional: Optional parameter description
        
    Returns:
        Description of return value
    """
    pass
```

**Common types:**
- `Optional[Type]` - For nullable values
- `Union[Type1, Type2]` - For multiple possible types
- `List[Type]` - For lists
- `Dict[str, Type]` - For dictionaries
- Import from `typing` module

### Error Handling

- **Descriptive messages** - Explain what went wrong and why
- **Explicit checks** - Don't rely on implicit assumptions
- **Handle edge cases** - Empty strings, None values, empty lists
- **Fail fast** - Catch errors early with clear messages

### Code Style

- **Follow PEP 8** - Python style guide
- **Descriptive names** - Variables and functions should be self-documenting
- **List comprehensions** - For simple transformations
- **Use `enumerate()`** - Over `range(len())` when you need index
- **Keep it simple** - Readability over cleverness

---

## Project-Specific Conventions

### Flash Fiction Pipeline

- **Modular stages** - All pipeline stages should be composable
- **Word count enforcement** - Limits must be enforced consistently
- **Conflict-first philosophy** - Embedded in scaffolding
- **Literary devices enhance** - Don't overwhelm the story
- **Extensible design** - Easy to add new features

### Module Patterns

```python
# Configuration constants at module level (UPPER_CASE)
CONFIG_VALUE = "default"

# Helper functions before main functions
def _helper_function():
    pass

# Main class/function at the end
class MainClass:
    pass
```

### Testing Considerations

- **Pure functions preferred** - Easier to test
- **Avoid global state** - Makes testing harder
- **Explicit dependencies** - Use dependency injection
- **Testable design** - Functions should be easily testable

---

## Common Patterns

### Text Manipulation

```python
# ✅ CORRECT
from .text_utils import split_sentences, join_sentences, clean_whitespace

sentences = split_sentences(text)
modified = [process(s) for s in sentences]
result = clean_whitespace(join_sentences(modified))
```

### Adding Content to Text

```python
# ✅ CORRECT
from .text_utils import insert_sentence, modify_sentence

# Insert new sentence before last
text = insert_sentence(text, "New sentence.", before_last=True)

# Modify first sentence
text = modify_sentence(text, 0, "prefix", position="start")
```

### Template Formatting

```python
# ✅ CORRECT
from .text_utils import format_template

template = "The {subject} {action} {object}."
defaults = {"subject": "character", "action": "faced", "object": "choice"}
result = format_template(template, defaults, subject="protagonist")
```

---

## Red Flags (Refactor When You See These)

- ⚠️ Same code pattern in 2+ places
- ⚠️ Function over 50 lines
- ⚠️ Module over 300 lines
- ⚠️ Manual string splitting/joining (use `text_utils.py`)
- ⚠️ Repeated regex patterns
- ⚠️ Circular imports
- ⚠️ Duplicate logic across modules
- ⚠️ Missing type hints
- ⚠️ Missing docstrings on public functions

---

## Documentation Standards

### Docstring Format (Every Word Earns Its Spot)

**Keep docstrings concise and impactful:**

```python
def function(param: str, optional: Optional[int] = None) -> str:
    """Brief description. Essential context only."""
    pass
```

**Extended format only when necessary:**

```python
def complex_function(param: str) -> str:
    """
    Brief description.
    
    Args:
        param: Essential parameter description
        
    Returns:
        Return value description
    """
    pass
```

**Rules:**
- One-line docstrings preferred
- Remove redundant words ("the function", "this method")
- Focus on "what" and "why", not "how"
- Only add Args/Returns if not obvious from type hints

### Comments

- **Explain "why" not "what"** - Code should be self-explanatory
- **Remove obvious comments** - Don't state what the code already shows
- **Keep comments current** - Update when code changes
- **Use comments for complex logic** - Explain non-obvious decisions
- **Every word earns its spot** - If a comment doesn't add value, remove it

### Documentation Hygiene (Project-Level)

**CRITICAL: Maintain excellent documentation hygiene to prevent overlap and clutter.**

#### Single Source of Truth Principle
- **No duplication** - Each piece of information lives in ONE place only
- **Reference, don't repeat** - Link to existing docs instead of copying content
- **Update the source** - When information changes, update the original document
- **Cross-reference** - Use anchor links: `[DRY Principles](#dry-principles)`

#### Documentation Categories

**Active Documentation (Keep in root):**
- `README.md` - Project overview, getting started, and doc map
- `CODING_STANDARDS.md` - Single source of truth for all standards
- `STYLE_PROCESSING.md` - Style-specific technical details (if actively used)

**Archive Candidates (Move to `_archive/` when done):**
- Planning documents, task lists, completed reviews (`ai-review-*.md` / `.json`)
- Obsolete documentation (superseded by newer docs)
- Temporary notes and scratch files

#### Archive Workflow

1. **Before committing** - Review all `.md` files in root directory
2. **Identify candidates** - Planning docs, completed tasks, obsolete content
3. **Move to archive** - `mv filename.md _archive/`
4. **Verify gitignore** - Ensure `_archive/` is excluded from git
5. **Never commit archived docs** - Archive stays local only

#### Rules

- ✅ **One doc per topic** - If you need to document something, check if it already exists
- ✅ **Archive when done** - Planning docs, completed tasks, obsolete content → `_archive/`
- ✅ **Reference existing docs** - Use links instead of duplicating information
- ✅ **Keep root clean** - Only active, essential documentation in root
- ❌ **Never duplicate** - Don't copy content between docs
- ❌ **Never commit archives** - `_archive/` must be gitignored
- ❌ **Never overlap** - Each piece of information in exactly one place

#### Documentation Structure

```
project-root/
├── README.md                    # Project overview + doc map
├── CODING_STANDARDS.md          # Single source of truth (standards)
├── STYLE_PROCESSING.md          # Style-specific docs (if active)
└── _archive/                    # Archived docs (gitignored)
```

---

## Quick Checklist

Before committing code, verify:

- [ ] Used `text_utils.py` for all text operations?
- [ ] No duplicated code patterns?
- [ ] Type hints on all functions?
- [ ] Docstrings on public functions?
- [ ] Imports organized correctly (stdlib, third-party, local)?
- [ ] Functions under 50 lines?
- [ ] No circular imports?
- [ ] Module follows single responsibility?
- [ ] Edge cases handled?
- [ ] Documentation hygiene: No overlapping docs, archived non-essential docs?

---

## Reference Links

- **`src/text_utils.py`** - Shared text processing utilities
- **`requirements.txt`** - Project dependencies
- **`.cursorrules`** - References this document for AI guidance

---

## Enforcement

- **Always check this document** before writing new code
- **Refactor existing code** to follow these standards when editing
- **When in doubt** - Prefer the DRY approach
- **Ask if unsure** - Should a pattern be extracted to a utility module?
