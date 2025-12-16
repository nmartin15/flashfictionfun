from src.pipeline import FlashFictionPipeline
from src.voice import Tone, NarrativeVoice

def main():
    # Create pipeline with creative enhancements enabled
    pipeline = FlashFictionPipeline(
        max_words=1000,
        tone=Tone.MELANCHOLIC,  # Optional: set tone
        enable_literary_devices=True,
        enable_themes=True,
    )

    # Option 1: Run full pipeline with all enhancements
    idea = "A candle flickers in a storm"
    final_story = pipeline.run(
        idea,
        include_sensory=True,
        include_metaphor=True,
        include_ambiguity=True,
        include_symbolism=True,
    )
    
    print("=" * 60)
    print("Flash Fiction Draft (Full Pipeline):")
    print("=" * 60)
    print(final_story)
    print()
    
    # Option 2: Step-by-step with inspection
    print("=" * 60)
    print("Step-by-Step Pipeline:")
    print("=" * 60)
    
    spark = pipeline.capture_spark(idea)
    print(f"Spark: {spark.get('spark', 'N/A')}")
    print(f"Tone: {spark.get('tone', 'N/A')}")
    print()
    
    outline = pipeline.micro_outline(spark)
    print(f"Setup: {outline.get('setup', 'N/A')[:100]}...")
    print(f"Conflict: {outline.get('conflict', 'N/A')}")
    print(f"Resolution: {outline.get('resolution', 'N/A')}")
    print()
    
    draft = pipeline.draft(outline)
    print(f"Draft (before compression): {draft[:200]}...")
    print()
    
    compressed = pipeline.compress(draft)
    print(f"Compressed: {compressed[:200]}...")
    print()
    
    polished = pipeline.polish(compressed)
    print(f"Final Polished Story:")
    print(polished)

if __name__ == "__main__":
    main()

