/**
 * StoryBrowser component for viewing and managing saved stories.
 */
import { useState, useEffect } from 'react'
import { listStories, getStory } from '../api'
import './StoryBrowser.css'

export default function StoryBrowser({ onLoadStory }) {
  const [stories, setStories] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedStory, setSelectedStory] = useState(null)

  useEffect(() => {
    loadStories()
  }, [])

  const loadStories = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await listStories()
      setStories(data.stories || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleViewStory = async (filename) => {
    try {
      const data = await getStory(filename)
      setSelectedStory(data)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleLoadIntoEditor = () => {
    if (selectedStory && onLoadStory) {
      onLoadStory(selectedStory.story)
    }
  }

  return (
    <section className="story-browser">
      <div className="browser-header">
        <h2>Saved Stories</h2>
        <button onClick={loadStories} className="refresh-btn" disabled={loading}>
          {loading ? 'Loading...' : 'Refresh'}
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      {loading && stories.length === 0 ? (
        <p className="loading">Loading stories...</p>
      ) : stories.length === 0 ? (
        <p className="empty">No saved stories yet.</p>
      ) : (
        <div className="browser-content">
          <div className="stories-list">
            <h3>Stories ({stories.length})</h3>
            <ul>
              {stories.map((story) => (
                <li
                  key={story.filename}
                  className={selectedStory?.filename === story.filename ? 'active' : ''}
                  onClick={() => handleViewStory(story.filename)}
                >
                  {story.filename.replace('.md', '')}
                </li>
              ))}
            </ul>
          </div>

          {selectedStory && (
            <div className="story-preview">
              <div className="preview-header">
                <h3>{selectedStory.filename.replace('.md', '')}</h3>
                <button onClick={handleLoadIntoEditor} className="load-btn">
                  Load into Editor
                </button>
              </div>
              <div className="preview-content">
                {selectedStory.story.split('\n').map((para, i) => (
                  <p key={i}>{para || '\u00A0'}</p>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </section>
  )
}

