/**
 * API client for Flash Fiction Generator.
 * Centralizes all API calls for better separation of concerns.
 */

const API_BASE = '/api'

/**
 * Fetch all available flash fiction styles grouped by category.
 * @returns {Promise<Object>} Styles grouped by category
 */
export async function fetchStyles() {
  const response = await fetch(`${API_BASE}/styles`)
  if (!response.ok) {
    throw new Error('Failed to fetch styles')
  }
  return response.json()
}

/**
 * Generate a flash fiction story from text input.
 * @param {string} text - The spark/input text
 * @param {string} style - The selected style identifier
 * @returns {Promise<{story: string, word_count: number, spark: string}>}
 */
export async function generateStory(text, style = 'default') {
  const response = await fetch(`${API_BASE}/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, style }),
  })
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to generate story' }))
    throw new Error(error.detail || 'Failed to generate story')
  }
  
  return response.json()
}

/**
 * Save a story to the server.
 * @param {string} story - The story content
 * @param {string} filename - Optional filename
 * @returns {Promise<{message: string, filename: string, path: string}>}
 */
export async function saveStory(story, filename = null) {
  const response = await fetch(`${API_BASE}/stories/save`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ story, filename }),
  })
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to save story' }))
    throw new Error(error.detail || 'Failed to save story')
  }
  
  return response.json()
}

/**
 * List all saved stories.
 * @returns {Promise<{stories: Array<{filename: string, path: string}>}>}
 */
export async function listStories() {
  const response = await fetch(`${API_BASE}/stories`)
  if (!response.ok) {
    throw new Error('Failed to fetch stories')
  }
  return response.json()
}

/**
 * Get a specific story by filename.
 * @param {string} filename - The story filename
 * @returns {Promise<{story: string, filename: string}>}
 */
export async function getStory(filename) {
  const response = await fetch(`${API_BASE}/stories/${encodeURIComponent(filename)}`)
  if (!response.ok) {
    if (response.status === 404) {
      throw new Error('Story not found')
    }
    throw new Error('Failed to fetch story')
  }
  return response.json()
}

