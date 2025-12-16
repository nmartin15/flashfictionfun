# Creative Enhancements Implementation Plan

## Module Structure

### 1. **src/spark.py** - Spark Extraction & Analysis
- Image analysis (extract visual elements, mood, potential conflicts)
- Line parsing (extract emotional tone, narrative direction)
- Concept expansion (develop seed ideas into rich sparks)

### 2. **src/conflict.py** - Conflict-First Scaffolding
- Conflict types: internal, external, moral, interpersonal, environmental
- Conflict intensity levels (subtle to explosive)
- Unexpected conflict sources
- Conflict escalation patterns

### 3. **src/compression.py** - Smart Compression
- Semantic compression (preserve meaning, not just truncate)
- Remove redundancy while keeping emotional beats
- Strengthen language (replace weak phrases)
- Preserve key moments and conflict

### 4. **src/literary_devices.py** - Literary Device Injection
- Metaphor and imagery generation
- Sensory details (sight, sound, texture, smell, taste)
- Ambiguity and subtext layers
- Symbolic elements

### 5. **src/voice.py** - Voice & Style Parameters
- Narrative voice (first, second, third person)
- Tone options (dark, whimsical, melancholic, urgent, etc.)
- Sentence rhythm and pacing control
- Style templates

### 6. **src/word_choice.py** - Word Optimization
- Replace weak words with stronger alternatives
- Concrete, specific language preference
- Remove filler words
- Strengthen verbs and nouns

### 7. **src/themes.py** - Thematic Layering
- Theme embedding (subtle integration)
- Subtext and double meanings
- Resonance through repetition/variation
- Symbolic connections

### 8. **src/resolution.py** - Twist/Resolution Variety
- Open endings
- Emotional punches
- Implied consequences
- Subverted expectations
- Twist types (revelation, irony, reversal)

## Implementation Order

1. Core utilities (word_choice, compression)
2. Conflict generation (conflict.py)
3. Spark extraction (spark.py)
4. Resolution variety (resolution.py)
5. Literary devices (literary_devices.py)
6. Voice & style (voice.py)
7. Thematic layering (themes.py)
8. Pipeline integration (update pipeline.py to use all modules)

## Dependencies
- Standard library: re, random, typing, dataclasses, enum
- Optional: nltk (for word analysis), PIL/Pillow (for image processing if needed)

