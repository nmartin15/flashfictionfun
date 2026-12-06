# Standard library
from pathlib import Path
from typing import Dict, Optional, Union, TYPE_CHECKING

# Third-party
# (none)

# Local
from .spark import capture_spark as spark_capture
from .conflict import create_conflict_scaffold, generate_conflict, ConflictType, ConflictIntensity
from .resolution import generate_resolution, match_resolution_to_conflict, ResolutionType
from .compression import smart_compress, count_words
from .drafting import expand_to_prose
from .llm import draft_with_openrouter, is_llm_configured
from .text_utils import remove_em_dashes, truncate_to_word_count
from .voice import apply_voice_style, NarrativeVoice, Tone

if TYPE_CHECKING:
    from .style_processors import StyleProcessor


class FlashFictionPipeline:
    """
    Pipeline for generating flash fiction drafts with creative enhancements.
    Stages:
      1. capture_spark → seed idea (with extraction and analysis)
      2. micro_outline → one-moment arc (conflict-first scaffolding)
      3. draft → OpenRouter prose when configured, else rule-based expansion
      4. compress → enforce brevity (smart semantic compression)
      5. polish → light voice/style pass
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
        use_llm: Optional[bool] = None,
        style_name: Optional[str] = None,
    ):
        self.max_words = max_words
        self.voice = voice
        self.tone = tone
        self.pacing = pacing
        self.enable_literary_devices = enable_literary_devices
        self.enable_themes = enable_themes
        self.style_processor = style_processor
        # None → auto (use LLM when key is configured)
        self.use_llm = use_llm
        self.style_name = style_name
        self.last_used_llm = False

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
            "setup": spark_text,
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

    def _target_words(self) -> int:
        if self.style_processor:
            return self.style_processor.target_words
        return self.max_words

    def _should_use_llm(self) -> bool:
        if self.use_llm is False:
            return False
        if self.use_llm is True:
            return is_llm_configured()
        return is_llm_configured()

    def draft(self, outline: Dict[str, str], spark: Optional[Dict] = None) -> str:
        """Draft prose via OpenRouter when enabled, else rule-based expansion."""
        target = self._target_words()
        spark = spark or {}
        spark_text = spark.get("spark") or outline.get("setup") or ""

        draft = None
        self.last_used_llm = False
        if self._should_use_llm():
            draft = draft_with_openrouter(
                spark_text=spark_text,
                outline=outline,
                target_words=target,
                style_name=self.style_name,
            )
            if draft:
                self.last_used_llm = True
                # Do not run style draft templates on LLM prose — they mangle it.
                return draft

        draft = expand_to_prose(outline, spark=spark, target_words=target)

        if self.style_processor and self.style_processor.draft_template:
            draft = self.style_processor.process_draft(draft)

        return draft

    def compress(self, draft: str) -> str:
        """
        Enforce upper word limit. LLM drafts: soft truncate only.
        Rule-based drafts: existing smart compression path.
        """
        target = self.style_processor.target_words if self.style_processor else self.max_words
        if count_words(draft) <= target:
            return draft

        # Preserve LLM prose — no heuristic rewriter
        if self.last_used_llm:
            return truncate_to_word_count(draft, target)

        if self.style_processor:
            compressed = self.style_processor.process_compression(draft)
        else:
            compressed = smart_compress(draft, self.max_words, preserve_meaning=True)

        word_count = count_words(compressed)
        if word_count > target:
            compressed = smart_compress(compressed, target, preserve_meaning=False)
            word_count = count_words(compressed)
            if word_count > target:
                compressed = truncate_to_word_count(compressed, target)

        return compressed

    def polish(
        self,
        draft: str,
        include_sensory: bool = True,
        include_metaphor: bool = True,
        include_ambiguity: bool = True,
        include_symbolism: bool = False,
    ) -> str:
        """Light finish. LLM drafts pass through untouched (length already enforced)."""
        _ = (include_sensory, include_metaphor, include_ambiguity, include_symbolism)
        polished = draft.strip()

        if self.last_used_llm:
            return remove_em_dashes(polished)

        polished = apply_voice_style(
            polished,
            voice=self.voice,
            tone=self.tone,
            pacing=self.pacing,
        )

        if self.style_processor and self.style_processor.polish_strategy:
            polished = self.style_processor.process_polish(polished, self)

        target_words = self.style_processor.target_words if self.style_processor else self.max_words
        word_count = count_words(polished)

        if word_count > target_words:
            polished = smart_compress(polished, target_words, preserve_meaning=True)
            word_count = count_words(polished)
            if word_count > target_words:
                polished = smart_compress(polished, target_words, preserve_meaning=False)
                word_count = count_words(polished)
                if word_count > target_words:
                    polished = truncate_to_word_count(polished, target_words)

        return remove_em_dashes(polished)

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
        draft = self.draft(outline, spark=spark)
        compressed = self.compress(draft)
        return self.polish(
            compressed,
            include_sensory=include_sensory,
            include_metaphor=include_metaphor,
            include_ambiguity=include_ambiguity,
            include_symbolism=include_symbolism,
        )

