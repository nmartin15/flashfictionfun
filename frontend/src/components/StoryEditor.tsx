import { useEffect, useState } from 'react'
import Toast from './Toast'
import './StoryEditor.css'

type StoryEditorProps = {
  story: string
  onStoryChange: (story: string) => void
  wordCount: number
  onSave: () => void
  onRegenerate: () => void
  loading: boolean
  successMessage: string
  error: string
  onClearToast?: () => void
  usedLlm?: boolean
}

export default function StoryEditor({
  story,
  onStoryChange,
  wordCount,
  onSave,
  onRegenerate,
  loading,
  successMessage,
  error,
  onClearToast,
  usedLlm = false,
}: StoryEditorProps) {
  const [isEditing, setIsEditing] = useState(false)
  const [editedStory, setEditedStory] = useState(story)
  const [copyMessage, setCopyMessage] = useState('')

  useEffect(() => {
    setEditedStory(story)
  }, [story])

  const handleEdit = () => {
    setIsEditing(true)
    setEditedStory(story)
  }

  const handleSaveEdit = () => {
    onStoryChange(editedStory)
    setIsEditing(false)
  }

  const handleCancel = () => {
    setEditedStory(story)
    setIsEditing(false)
  }

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(story)
      setCopyMessage('Copied to clipboard')
      setTimeout(() => setCopyMessage(''), 2500)
    } catch {
      setCopyMessage('Could not copy')
      setTimeout(() => setCopyMessage(''), 2500)
    }
  }

  const currentWordCount = isEditing
    ? editedStory.trim().split(/\s+/).filter((w) => w.length > 0).length
    : wordCount

  return (
    <section className="story-editor story-appear">
      <div className="story-header">
        <h2>Your Flash Fiction</h2>
        <div className="meta">
          <span className="word-count">{currentWordCount} words</span>
          {usedLlm && <span className="llm-badge">OpenRouter</span>}
          <button type="button" onClick={handleCopy} className="copy-btn">
            Copy
          </button>
          {!isEditing && (
            <button type="button" onClick={handleEdit} className="edit-btn">
              Edit
            </button>
          )}
          <button type="button" onClick={onSave} className="save-btn">
            Save Story
          </button>
        </div>
      </div>

      {successMessage && (
        <Toast message={successMessage} tone="success" onDismiss={onClearToast} />
      )}
      {copyMessage && <Toast message={copyMessage} tone="info" />}
      {error && <p className="error">{error}</p>}

      {isEditing ? (
        <div className="editor-mode">
          <textarea
            value={editedStory}
            onChange={(e) => setEditedStory(e.target.value)}
            className="story-textarea"
            rows={15}
          />
          <div className="editor-actions">
            <button type="button" onClick={handleSaveEdit} className="save-edit-btn">
              Save Changes
            </button>
            <button type="button" onClick={handleCancel} className="cancel-btn">
              Cancel
            </button>
          </div>
        </div>
      ) : (
        <div className="story-content">
          {story.split('\n').map((para, i) => (
            <p key={i}>{para || '\u00A0'}</p>
          ))}
        </div>
      )}

      <button
        type="button"
        onClick={onRegenerate}
        disabled={loading}
        className={`regenerate-btn ${loading ? 'is-loading' : ''}`}
      >
        Regenerate
      </button>
    </section>
  )
}
