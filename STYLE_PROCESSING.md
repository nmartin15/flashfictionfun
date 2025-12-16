# Style Processing Rules - Flash Fiction Pipeline

**Each style is a template block with structural logic and processing rules.**

> 📋 **Reference**: [CODING_STANDARDS.md](CODING_STANDARDS.md) for coding standards

## How Styles Work

Each flash fiction style defines:
1. **Outline Template** - How to structure the outline/scaffold
2. **Draft Template** - How to format the draft (structure, format)
3. **Compression Strategy** - How to compress (word count, method)
4. **Polish Strategy** - How to polish (stylistic markers)

## Form Styles - Structural Templates

### Drabble (100 words)
- **Compression**: Exactly 100 words (truncate or pad)
- **Processing**: Strict word-count enforcement

### Epistolary flash
- **Draft**: Letter/diary/message format
- **Processing**: Block processed as letters, diary entries, or messages

### Dialogue-only flash
- **Draft**: Alternating speaker lines
- **Processing**: No narration allowed, pure dialogue format

### List story
- **Draft**: Enumerated items
- **Processing**: Each item implies narrative progression

### Prose poem
- **Draft**: Line breaks, rhythm-focused
- **Compression**: Preserves poetic rhythm
- **Processing**: Imagery emphasis rather than plot

### Fragmentary / Ergodic
- **Draft**: Non-linear, fragmented structure
- **Processing**: Breaks into fragments with gaps

### Twitterature
- **Draft**: Tweet-sized chunks (280 words)
- **Processing**: Social media format, conversational

## Genre Styles - Genre-Specific Processing

### Horror
- **Outline**: Tension escalation
- **Polish**: Sharp twist at end
- **Processing**: Block processed with tension build-up and sudden reveal

### Romance
- **Outline**: Setup → connection → disruption → resolution
- **Processing**: Emotional beats structure

### Speculative
- **Outline**: World-building compressed into few sentences, then conflict
- **Processing**: Sci-fi/fantasy world compressed, then story

### Satirical
- **Polish**: Irony, exaggeration, critique in tone
- **Processing**: Block processed with embedded irony and critique

## Stylistic Approaches - Narrative Techniques

### Twist ending
- **Outline**: Misdirection setup
- **Polish**: Final line delivers reversal
- **Processing**: Misdirection until final line

### Implied narrative
- **Polish**: Creates gaps for reader inference
- **Processing**: Block processed with gaps; reader infers missing events

### Mood piece
- **Outline**: Focus on atmosphere, minimal plot
- **Polish**: Sensory detail and atmosphere emphasis
- **Processing**: Sensory detail and atmosphere; minimal plot

### Object-centered
- **Outline**: Centers on object
- **Polish**: Description drives implied story
- **Processing**: Object description drives story

### Second-person
- **Polish**: Consistent "you" narration
- **Processing**: Immersive and directive

### Minimalist
- **Compression**: Aggressive, stripped prose
- **Polish**: Short sentences, no adjectives
- **Processing**: Stripped prose; short sentences, no adjectives

### Maximalist
- **Polish**: Dense imagery, long sentences
- **Processing**: Dense imagery; long sentences, layered detail

## Processing Flow

```
Spark → Outline (style-specific) → Draft (style-specific format) 
→ Compression (style-specific) → Polish (style-specific markers)
```

Each style applies its template blocks at the appropriate pipeline stage.

## Implementation

See:
- `src/style_processors.py` - Style processor template blocks
- `backend/styles.py` - Style definitions with processors
- `src/pipeline.py` - Pipeline integration

