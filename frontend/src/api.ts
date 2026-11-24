/**
 * API client for Flash Fiction Generator.
 */

const API_BASE = import.meta.env.VITE_API_BASE?.replace(/\/$/, '') || '/api'

export type StyleInfo = {
  name: string
  description?: string
  tone?: string
  voice?: string
}

export type StylesGrouped = Record<string, Record<string, StyleInfo>>

export type StoryResponse = {
  story: string
  word_count: number
  spark: string
  used_llm?: boolean
}

export type HealthResponse = {
  status: string
  llm_available: boolean
}

export type SaveResponse = {
  message: string
  filename: string
  path: string
}

export type StoryListItem = {
  filename: string
  path: string
  title?: string
  created?: string
  style?: string
  word_count?: string
}

export type StoriesListResponse = {
  stories: StoryListItem[]
}

export type StoryContentResponse = {
  story: string
  filename: string
  spark?: string
  style?: string
  used_llm?: boolean
}

async function parseError(response: Response, fallback: string): Promise<string> {
  const error = await response.json().catch(() => ({ detail: fallback }))
  return (error as { detail?: string }).detail || fallback
}

export async function fetchStyles(): Promise<StylesGrouped> {
  const response = await fetch(`${API_BASE}/styles`)
  if (!response.ok) {
    throw new Error('Failed to fetch styles')
  }
  return response.json()
}

export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/health`)
  if (!response.ok) {
    throw new Error('Failed to fetch health')
  }
  return response.json()
}

export async function generateStory(
  text: string,
  style = 'default',
  maxWords = 1000,
  useLlm: boolean | null = null,
): Promise<StoryResponse> {
  const body: Record<string, unknown> = { text, style, max_words: maxWords }
  if (useLlm !== null) {
    body.use_llm = useLlm
  }
  const response = await fetch(`${API_BASE}/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })

  if (!response.ok) {
    throw new Error(await parseError(response, 'Failed to generate story'))
  }

  return response.json()
}

export async function saveStory(
  story: string,
  filename: string | null = null,
): Promise<SaveResponse> {
  const response = await fetch(`${API_BASE}/stories/save`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ story, filename }),
  })

  if (!response.ok) {
    throw new Error(await parseError(response, 'Failed to save story'))
  }

  return response.json()
}

export async function listStories(): Promise<StoriesListResponse> {
  const response = await fetch(`${API_BASE}/stories`)
  if (!response.ok) {
    throw new Error('Failed to fetch stories')
  }
  return response.json()
}

export async function getStory(filename: string): Promise<StoryContentResponse> {
  const response = await fetch(`${API_BASE}/stories/${encodeURIComponent(filename)}`)
  if (!response.ok) {
    if (response.status === 404) {
      throw new Error('Story not found')
    }
    throw new Error('Failed to fetch story')
  }
  return response.json()
}

export async function deleteStory(
  filename: string,
): Promise<{ message: string; filename: string }> {
  const response = await fetch(`${API_BASE}/stories/${encodeURIComponent(filename)}`, {
    method: 'DELETE',
  })

  if (!response.ok) {
    if (response.status === 404) {
      throw new Error('Story not found')
    }
    throw new Error(await parseError(response, 'Failed to delete story'))
  }

  return response.json()
}
