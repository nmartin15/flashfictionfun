import { useState, useEffect } from 'react'
import { fetchStyles, generateStory, saveStory } from './api'
import InputSection from './components/InputSection'
import StoryEditor from './components/StoryEditor'
import StoryBrowser from './components/StoryBrowser'
import './App.css'

function App() {
  const [input, setInput] = useState('')
  const [story, setStory] = useState('')
  const [wordCount, setWordCount] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [successMessage, setSuccessMessage] = useState('')
  const [styles, setStyles] = useState({})
  const [selectedCategory, setSelectedCategory] = useState('')
  const [selectedStyle, setSelectedStyle] = useState('default')
  const [showBrowser, setShowBrowser] = useState(false)

  // Load styles on mount
  useEffect(() => {
    loadStyles()
  }, [])

  const loadStyles = async () => {
    try {
      const res = await fetch('/api/styles')
      if (!res.ok) {
        throw new Error('Failed to load styles')
      }
      const data = await res.json()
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
    } catch (err) {
      console.error('Failed to load styles:', err)
      setError('Failed to load styles. Please try again later.')
    }
  }

  const handleGenerate = async () => {
    if (!input.trim()) {
      setError('Please enter some text to generate a story')
      return
    }

    setLoading(true)
    setError('')
    
    try {
      const data = await generateStory(input, selectedStyle)
      setStory(data.story)
      setWordCount(data.word_count)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async () => {
    if (!story.trim()) return

    try {
      await saveStory(story)
      setSuccessMessage('Story saved successfully!')
      setError('')
      // Clear success message after 3 seconds
      setTimeout(() => setSuccessMessage(''), 3000)
    } catch (err) {
      setError(`Failed to save story: ${err.message}`)
      setSuccessMessage('')
    }
  }

  const handleStoryChange = (newStory) => {
    setStory(newStory)
    setWordCount(newStory.trim().split(/\s+/).filter(w => w.length > 0).length)
  }

  const handleLoadStory = (loadedStory) => {
    setStory(loadedStory)
    setWordCount(loadedStory.trim().split(/\s+/).filter(w => w.length > 0).length)
    setShowBrowser(false)
    // Scroll to story section
    setTimeout(() => {
      document.querySelector('.story-editor')?.scrollIntoView({ behavior: 'smooth' })
    }, 100)
  }

  return (
    <div className="app">
      <header>
        <h1>Flash Fiction Generator</h1>
        <p className="subtitle">Every word earns its spot. ≤1000 words.</p>
      </header>

      <main>
        <div className="main-tabs">
          <button
            className={`tab-btn ${!showBrowser ? 'active' : ''}`}
            onClick={() => setShowBrowser(false)}
          >
            Generate
          </button>
          <button
            className={`tab-btn ${showBrowser ? 'active' : ''}`}
            onClick={() => setShowBrowser(true)}
          >
            Saved Stories
          </button>
        </div>

        {!showBrowser ? (
          <>
            <InputSection
              input={input}
              onInputChange={setInput}
              styles={styles}
              selectedCategory={selectedCategory}
              selectedStyle={selectedStyle}
              onCategoryChange={setSelectedCategory}
              onStyleChange={setSelectedStyle}
              onGenerate={handleGenerate}
              loading={loading}
              error={error}
            />

            {story && (
              <StoryEditor
                story={story}
                onStoryChange={handleStoryChange}
                wordCount={wordCount}
                onSave={handleSave}
                onRegenerate={handleGenerate}
                loading={loading}
                successMessage={successMessage}
                error={error}
              />
            )}
          </>
        ) : (
          <StoryBrowser onLoadStory={handleLoadStory} />
        )}
      </main>
    </div>
  )
}

export default App
