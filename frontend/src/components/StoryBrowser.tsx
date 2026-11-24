import { useCallback, useEffect, useState } from 'react'
import { deleteStory, getStory, listStories, type StoryContentResponse, type StoryListItem } from '../api'
import ConfirmDialog from './ConfirmDialog'
import './StoryBrowser.css'

type StoryBrowserProps = {
  onLoadStory: (story: string) => void
}

export default function StoryBrowser({ onLoadStory }: StoryBrowserProps) {
  const [stories, setStories] = useState<StoryListItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedStory, setSelectedStory] = useState<StoryContentResponse | null>(null)
  const [pendingDelete, setPendingDelete] = useState<string | null>(null)

  const loadStories = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const data = await listStories()
      setStories(data.stories || [])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load stories')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadStories()
  }, [loadStories])

  const handleViewStory = async (filename: string) => {
    try {
      const data = await getStory(filename)
      setSelectedStory(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load story')
    }
  }

  const handleLoadIntoEditor = () => {
    if (selectedStory) {
      onLoadStory(selectedStory.story)
    }
  }

  const confirmDelete = async () => {
    if (!pendingDelete) return
    const filename = pendingDelete
    setPendingDelete(null)
    try {
      await deleteStory(filename)
      setStories((prev) => prev.filter((s) => s.filename !== filename))
      if (selectedStory?.filename === filename) {
        setSelectedStory(null)
      }
      setError('')
    } catch (err) {
      setError(
        `Failed to delete story: ${err instanceof Error ? err.message : 'Unknown error'}`,
      )
    }
  }

  return (
    <section className="story-browser">
      <div className="browser-header">
        <h2>Saved Stories</h2>
        <button type="button" onClick={() => void loadStories()} className="refresh-btn" disabled={loading}>
          {loading ? 'Loading…' : 'Refresh'}
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      {loading && stories.length === 0 ? (
        <p className="loading">Loading stories…</p>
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
                >
                  <button
                    type="button"
                    className="story-select"
                    onClick={() => void handleViewStory(story.filename)}
                  >
                    {story.title || story.filename.replace(/\.md$/, '')}
                  </button>
                  <button
                    type="button"
                    className="delete-story-btn"
                    onClick={() => setPendingDelete(story.filename)}
                    title="Delete story"
                    aria-label={`Delete ${story.filename}`}
                  >
                    ×
                  </button>
                </li>
              ))}
            </ul>
          </div>

          {selectedStory && (
            <div className="story-preview">
              <div className="preview-header">
                <h3>{selectedStory.spark || selectedStory.filename.replace(/\.md$/, '')}</h3>
                <div className="preview-actions">
                  <button type="button" onClick={handleLoadIntoEditor} className="load-btn">
                    Load into Editor
                  </button>
                  <button
                    type="button"
                    onClick={() => setPendingDelete(selectedStory.filename)}
                    className="delete-btn"
                  >
                    Delete
                  </button>
                </div>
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

      <ConfirmDialog
        open={Boolean(pendingDelete)}
        title="Delete story?"
        message={`Delete “${pendingDelete?.replace('.md', '') ?? ''}”? This cannot be undone.`}
        confirmLabel="Delete"
        onConfirm={() => void confirmDelete()}
        onCancel={() => setPendingDelete(null)}
      />
    </section>
  )
}
