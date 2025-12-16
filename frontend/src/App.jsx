import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [input, setInput] = useState('')
  const [story, setStory] = useState('')
  const [wordCount, setWordCount] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [styles, setStyles] = useState({})
  const [selectedCategory, setSelectedCategory] = useState('')
  const [selectedStyle, setSelectedStyle] = useState('default')

  // Load styles on mount
  useEffect(() => {
    fetch('/api/styles')
      .then(res => res.json())
      .then(data => {
        setStyles(data)
        // Set initial category to first available
        const firstCategory = Object.keys(data)[0]
        if (firstCategory) {
          setSelectedCategory(firstCategory)
          const firstStyle = Object.keys(data[firstCategory])[0]
          if (firstStyle) {
            setSelectedStyle(firstStyle)
          }
        }
      })
      .catch(err => console.error('Failed to load styles:', err))
  }, [])

  const generateStory = async () => {
    if (!input.trim()) {
      setError('Please enter some text to generate a story')
      return
    }

    setLoading(true)
    setError('')
    
    try {
      const response = await fetch('/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          text: input,
          style: selectedStyle,
        }),
      })

      if (!response.ok) {
        throw new Error('Failed to generate story')
      }

      const data = await response.json()
      setStory(data.story)
      setWordCount(data.word_count)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const saveStory = async () => {
    if (!story.trim()) return

    try {
      await fetch('/api/stories/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ story }),
      })
      alert('Story saved!')
    } catch (err) {
      alert('Failed to save story')
    }
  }

  return (
    <div className="app">
      <header>
        <h1>Flash Fiction Generator</h1>
        <p className="subtitle">Every word earns its spot. ≤1000 words.</p>
      </header>

      <main>
        <section className="input-section">
          <h2>Enter Your Spark</h2>
          <div className="style-selector">
            <div className="style-group">
              <label htmlFor="category-select">Category:</label>
              <select
                id="category-select"
                value={selectedCategory}
                onChange={(e) => {
                  setSelectedCategory(e.target.value)
                  // Auto-select first style in category
                  const firstStyle = Object.keys(styles[e.target.value] || {})[0]
                  if (firstStyle) setSelectedStyle(firstStyle)
                }}
                className="style-dropdown"
              >
                {Object.keys(styles).map((category) => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </select>
            </div>
            <div className="style-group">
              <label htmlFor="style-select">Style:</label>
              <select
                id="style-select"
                value={selectedStyle}
                onChange={(e) => setSelectedStyle(e.target.value)}
                className="style-dropdown"
                disabled={!selectedCategory || !styles[selectedCategory]}
              >
                {selectedCategory && styles[selectedCategory] && 
                  Object.entries(styles[selectedCategory]).map(([key, style]) => (
                    <option key={key} value={key}>
                      {style.name} {style.description ? `- ${style.description}` : ''}
                    </option>
                  ))
                }
              </select>
            </div>
          </div>
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="A candle flickers in a storm...&#10;&#10;Enter any text: an image, a line, a concept. The pipeline will transform it into unique flash fiction."
            rows={6}
          />
          <button onClick={generateStory} disabled={loading}>
            {loading ? 'Generating...' : 'Generate Flash Fiction'}
          </button>
          {error && <p className="error">{error}</p>}
        </section>

        {story && (
          <section className="story-section">
            <div className="story-header">
              <h2>Your Flash Fiction</h2>
              <div className="meta">
                <span className="word-count">{wordCount} words</span>
                <button onClick={saveStory} className="save-btn">Save Story</button>
              </div>
            </div>
            <div className="story-content">
              {story.split('\n').map((para, i) => (
                <p key={i}>{para || '\u00A0'}</p>
              ))}
            </div>
            <button onClick={generateStory} disabled={loading} className="regenerate-btn">
              Regenerate
            </button>
          </section>
        )}
      </main>
    </div>
  )
}

export default App

