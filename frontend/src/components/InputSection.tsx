import type { StylesGrouped } from '../api'
import StyleSelector from './StyleSelector'
import './InputSection.css'

type InputSectionProps = {
  input: string
  onInputChange: (value: string) => void
  styles: StylesGrouped
  selectedCategory: string
  selectedStyle: string
  onCategoryChange: (category: string) => void
  onStyleChange: (style: string) => void
  onGenerate: () => void
  loading: boolean
  error: string
  maxWords: number
  onMaxWordsChange: (value: number) => void
  llmAvailable?: boolean
  useLlm?: boolean
  onUseLlmChange?: (value: boolean) => void
}

export default function InputSection({
  input,
  onInputChange,
  styles,
  selectedCategory,
  selectedStyle,
  onCategoryChange,
  onStyleChange,
  onGenerate,
  loading,
  error,
  maxWords,
  onMaxWordsChange,
  llmAvailable = false,
  useLlm = false,
  onUseLlmChange,
}: InputSectionProps) {
  return (
    <section className="input-section">
      <StyleSelector
        styles={styles}
        selectedCategory={selectedCategory}
        selectedStyle={selectedStyle}
        onCategoryChange={onCategoryChange}
        onStyleChange={onStyleChange}
      />
      <div className="max-words-control">
        <label htmlFor="max-words">
          Maximum words <span className="word-count-value">{maxWords}</span>
        </label>
        <input
          id="max-words"
          type="range"
          min={300}
          max={1000}
          step={50}
          value={maxWords}
          onChange={(e) => onMaxWordsChange(parseInt(e.target.value, 10))}
          disabled={loading}
        />
        <div className="word-count-range">
          <span>300</span>
          <span>1000</span>
        </div>
      </div>
      {llmAvailable && onUseLlmChange && (
        <label className="llm-toggle" htmlFor="use-llm">
          <input
            id="use-llm"
            type="checkbox"
            checked={useLlm}
            onChange={(e) => onUseLlmChange(e.target.checked)}
            disabled={loading}
          />
          <span>Enhance with AI (OpenRouter)</span>
        </label>
      )}
      <textarea
        value={input}
        onChange={(e) => onInputChange(e.target.value)}
        placeholder="A candle flickers in a storm…&#10;&#10;Enter an image, a line, a concept. We’ll turn it into flash fiction."
        rows={6}
        disabled={loading}
      />
      <button
        type="button"
        className={`generate-btn ${loading ? 'is-loading' : ''}`}
        onClick={onGenerate}
        disabled={loading}
      >
        {loading ? 'Generating…' : 'Generate Flash Fiction'}
      </button>
      {error && <p className="error">{error}</p>}
    </section>
  )
}
