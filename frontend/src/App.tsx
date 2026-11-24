import { useState } from 'react'
import { saveStory } from './api'
import InputSection from './components/InputSection'
import StoryEditor from './components/StoryEditor'
import StoryBrowser from './components/StoryBrowser'
import Toast from './components/Toast'
import { useGenerate } from './hooks/useGenerate'
import { useStyles } from './hooks/useStyles'
import './App.css'

function App() {
  const {
    styles,
    selectedCategory,
    setSelectedCategory,
    selectedStyle,
    setSelectedStyle,
    error: stylesError,
  } = useStyles()

  const {
    input,
    setInput,
    story,
    wordCount,
    maxWords,
    setMaxWords,
    loading,
    error: generateError,
    setError,
    llmAvailable,
    useLlm,
    setUseLlm,
    usedLlm,
    handleGenerate,
    handleStoryChange,
    handleLoadStory,
  } = useGenerate()

  const [showBrowser, setShowBrowser] = useState(false)
  const [successMessage, setSuccessMessage] = useState('')

  const error = stylesError || generateError

  const onGenerate = () => {
    void handleGenerate(selectedStyle)
  }

  const handleSave = async () => {
    if (!story.trim()) return
    try {
      await saveStory(story)
      setSuccessMessage('Story saved successfully')
      setError('')
      setTimeout(() => setSuccessMessage(''), 3000)
    } catch (err) {
      setError(`Failed to save story: ${err instanceof Error ? err.message : 'Unknown error'}`)
      setSuccessMessage('')
    }
  }

  const onLoadStory = (loaded: string) => {
    handleLoadStory(loaded)
    setShowBrowser(false)
    setTimeout(() => {
      document.querySelector('.story-editor')?.scrollIntoView({ behavior: 'smooth' })
    }, 100)
  }

  return (
    <div className="app">
      <div className="atmosphere" aria-hidden="true" />
      <header className="hero">
        <p className="brand">Flash Fiction</p>
        <p className="tagline">Every word earns its spot.</p>
      </header>

      <main>
        <div className="main-tabs" role="tablist">
          <button
            type="button"
            role="tab"
            aria-selected={!showBrowser}
            className={`tab-btn ${!showBrowser ? 'active' : ''}`}
            onClick={() => setShowBrowser(false)}
          >
            Generate
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={showBrowser}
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
              onGenerate={onGenerate}
              loading={loading}
              error={error}
              maxWords={maxWords}
              onMaxWordsChange={setMaxWords}
              llmAvailable={llmAvailable}
              useLlm={useLlm}
              onUseLlmChange={setUseLlm}
            />

            {story && (
              <StoryEditor
                story={story}
                onStoryChange={handleStoryChange}
                wordCount={wordCount}
                onSave={() => void handleSave()}
                onRegenerate={onGenerate}
                loading={loading}
                successMessage={successMessage}
                error=""
                onClearToast={() => setSuccessMessage('')}
                usedLlm={usedLlm}
              />
            )}
          </>
        ) : (
          <StoryBrowser onLoadStory={onLoadStory} />
        )}
      </main>

      {successMessage && !story && (
        <Toast message={successMessage} tone="success" onDismiss={() => setSuccessMessage('')} />
      )}
    </div>
  )
}

export default App
