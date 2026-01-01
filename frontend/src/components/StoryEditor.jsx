/**
 * StoryEditor component with markdown editing capabilities.
 * Allows users to edit generated stories before saving.
 */
import { useState } from 'react'
import './StoryEditor.css'

export default function StoryEditor({ story, onStoryChange, wordCount, onSave, onRegenerate, loading, successMessage, error }) {
  const [isEditing, setIsEditing] = useState(false)
  const [editedStory, setEditedStory] = useState(story)

  const handleEdit = () => {
    setIsEditing(true)
    setEditedStory(story)
  }

  const handleSave = () => {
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
      alert('Story copied to clipboard!')
    } catch (err) {
      alert('Failed to copy story')
    }
  }

  const currentWordCount = isEditing 
    ? editedStory.trim().split(/\s+/).filter(w => w.length > 0).length
    : wordCount

  return (
    <div className="story-editor">
      <div className="story-header">
        <h2>Your Flash Fiction</h2>
        <div className="meta">
          <span className="word-count">{currentWordCount} words</span>
          <button onClick={handleCopy} className="copy-btn">Copy</button>
          {!isEditing && (
            <button onClick={handleEdit} className="edit-btn">Edit</button>
          )}
          <button onClick={onSave} className="save-btn">Save Story</button>
        </div>
      </div>

      {successMessage && <p className="success-message">{successMessage}</p>}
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
            <button onClick={handleSave} className="save-edit-btn">Save Changes</button>
            <button onClick={handleCancel} className="cancel-btn">Cancel</button>
          </div>
        </div>
      ) : (
        <div className="story-content">
          {story.split('\n').map((para, i) => (
            <p key={i}>{para || '\u00A0'}</p>
          ))}
        </div>
      )}

      <button onClick={onRegenerate} disabled={loading} className="regenerate-btn">
        Regenerate
      </button>
    </div>
  )
}

