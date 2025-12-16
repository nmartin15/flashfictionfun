from typing import Dict, Optional, Union, TYPE_CHECKING
from pathlib import Path

from .spark import capture_spark as spark_capture
from .conflict import create_conflict_scaffold, generate_conflict, ConflictType, ConflictIntensity
from .resolution import generate_resolution, match_resolution_to_conflict, ResolutionType
from .compression import smart_compress, count_words
from .word_choice import optimize_word_choice
from .literary_devices import inject_literary_devices
from .voice import apply_voice_style, NarrativeVoice, Tone, get_voice_config
from .themes import layer_themes, identify_theme

if TYPE_CHECKING:
    from .style_processors import StyleProcessor


class FlashFictionPipeline:
    """
    Pipeline for generating flash fiction drafts with creative enhancements.
    Stages:
      1. capture_spark → seed idea (with extraction and analysis)
      2. micro_outline → one-moment arc (conflict-first scaffolding)
      3. draft → compressed prose scaffold
      4. compress → enforce brevity (smart semantic compression)
      5. polish → refine for resonance (literary devices, voice, themes)
    """

    def __init__(
        self,
        max_words: int = 1000,
        voice: Optional[NarrativeVoice] = None,
        tone: Optional[Tone] = None,
        pacing: Optional[str] = None,
        enable_literary_devices: bool = True,
        enable_themes: bool = True,
        style_processor: Optional['StyleProcessor'] = None,
    ):
        self.max_words = max_words
        self.voice = voice
        self.tone = tone
        self.pacing = pacing
        self.enable_literary_devices = enable_literary_devices
        self.enable_themes = enable_themes
        self.style_processor = style_processor

    def capture_spark(self, idea: Union[str, Path]) -> Dict[str, str]:
        """Capture the core image, line, or concept with extraction and analysis."""
        return spark_capture(idea)

    def micro_outline(self, spark: Dict[str, str]) -> Dict[str, str]:
        """Define one moment, one conflict, one resolution/twist using conflict-first scaffolding."""
        spark_text = spark.get("spark", "")
        
        # Create conflict scaffold from spark
        conflict_scaffold = create_conflict_scaffold(spark_text)
        conflict = conflict_scaffold["conflict"]
        
        # Generate resolution that matches conflict
        resolution = match_resolution_to_conflict(conflict)
        
        outline = {
            "setup": f"Introduce character/context in a single beat. {spark_text}",
            "conflict": conflict["description"],
            "conflict_type": conflict["type"],
            "conflict_intensity": conflict["intensity"],
            "resolution": resolution["description"],
            "resolution_type": resolution["type"],
        }
        
        # Apply style-specific outline transformation
        if self.style_processor and self.style_processor.outline_template:
            outline = self.style_processor.process_outline(outline)
        
        return outline

    def draft(self, outline: Dict[str, str]) -> str:
        """Write compressed prose draft from outline."""
        setup = outline.get("setup", "")
        conflict = outline.get("conflict", "")
        resolution = outline.get("resolution", "")
        
        # Create draft connecting the elements
        draft = f"{setup} {conflict} {resolution}"
        
        # Optimize word choice during drafting
        draft = optimize_word_choice(draft)
        
        # Apply style-specific draft transformation
        if self.style_processor and self.style_processor.draft_template:
            draft = self.style_processor.process_draft(draft)
        
        return draft

    def compress(self, draft: str) -> str:
        """
        Smart compression: preserve meaning while enforcing word limit.
        Every word must earn its spot - strict word count enforcement.
        """
        # First pass: optimize word choice and remove fillers
        draft = optimize_word_choice(draft)
        from .word_choice import remove_fillers
        draft = remove_fillers(draft)
        
        # Use style-specific compression if available
        if self.style_processor:
            compressed = self.style_processor.process_compression(draft)
        else:
            compressed = smart_compress(draft, self.max_words, preserve_meaning=True)
        
        # Validate word count
        word_count = count_words(compressed)
        target = self.style_processor.target_words if self.style_processor else self.max_words
        
        if word_count > target:
            # Final aggressive compression
            compressed = smart_compress(compressed, target, preserve_meaning=False)
            word_count = count_words(compressed)
            if word_count > target:
                # Last resort: truncate
                words = compressed.split()
                compressed = ' '.join(words[:target])
                if compressed and compressed[-1] not in '.!?':
                    compressed += '.'
        
        return compressed

    def polish(
        self,
        draft: str,
        include_sensory: bool = True,
        include_metaphor: bool = True,
        include_ambiguity: bool = True,
        include_symbolism: bool = False,
    ) -> str:
        """Final pass: focus on resonance, ambiguity, and impact."""
        polished = draft.strip()
        
        # Apply literary devices
        if self.enable_literary_devices:
            polished = inject_literary_devices(
                polished,
                include_sensory=include_sensory,
                include_metaphor=include_metaphor,
                include_ambiguity=include_ambiguity,
                include_symbolism=include_symbolism,
            )
        
        # Apply voice and style
        polished = apply_voice_style(
            polished,
            voice=self.voice,
            tone=self.tone,
            pacing=self.pacing,
        )
        
        # Layer themes
        if self.enable_themes:
            theme = identify_theme(polished)
            polished = layer_themes(
                polished,
                theme=theme,
                add_subtext_layer=True,
                create_resonance_pattern=True,
            )
        
        # Final word choice optimization
        polished = optimize_word_choice(polished)
        
        # Apply style-specific polish
        if self.style_processor and self.style_processor.polish_strategy:
            polished = self.style_processor.process_polish(polished, self)
        
        # Ensure still under word limit after enhancements
        # Every word must earn its spot - strict enforcement
        target_words = self.style_processor.target_words if self.style_processor else self.max_words
        word_count = count_words(polished)
        
        if word_count > target_words:
            # Aggressive compression to meet target
            polished = smart_compress(polished, target_words, preserve_meaning=True)
            word_count = count_words(polished)
            
            if word_count > target_words:
                # More aggressive compression
                polished = smart_compress(polished, target_words, preserve_meaning=False)
                word_count = count_words(polished)
                
                if word_count > target_words:
                    # Last resort: truncate to exact word count
                    words = polished.split()
                    polished = ' '.join(words[:target_words])
                    if polished and polished[-1] not in '.!?':
                        polished += '.'
        
        return polished.strip()

    def run(
        self,
        idea: Union[str, Path],
        include_sensory: bool = True,
        include_metaphor: bool = True,
        include_ambiguity: bool = True,
        include_symbolism: bool = False,
    ) -> str:
        """Orchestrate pipeline from spark to polished draft."""
        spark = self.capture_spark(idea)
        outline = self.micro_outline(spark)
        draft = self.draft(outline)
        compressed = self.compress(draft)
        return self.polish(
            compressed,
            include_sensory=include_sensory,
            include_metaphor=include_metaphor,
            include_ambiguity=include_ambiguity,
            include_symbolism=include_symbolism,
        )

