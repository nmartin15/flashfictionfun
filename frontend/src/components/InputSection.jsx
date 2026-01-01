/**
 * InputSection component for entering spark text and generating stories.
 */
import StyleSelector from './StyleSelector'
import './InputSection.css'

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
  error 
}) {
  return (
    <section className="input-section">
      <h2>Enter Your Spark</h2>
      <StyleSelector
        styles={styles}
        selectedCategory={selectedCategory}
        selectedStyle={selectedStyle}
        onCategoryChange={onCategoryChange}
        onStyleChange={onStyleChange}
      />
      <textarea
        value={input}
        onChange={(e) => onInputChange(e.target.value)}
        placeholder="A candle flickers in a storm...&#10;&#10;Enter any text: an image, a line, a concept. The pipeline will transform it into unique flash fiction."
        rows={6}
      />
      <button onClick={onGenerate} disabled={loading}>
        {loading ? 'Generating...' : 'Generate Flash Fiction'}
      </button>
      {error && <p className="error">{error}</p>}
    </section>
  )
}

