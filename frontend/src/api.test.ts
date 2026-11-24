import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fetchStyles, generateStory } from './api'

describe('api client', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('fetchStyles returns json on success', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({ Default: { default: { name: 'Default' } } }),
      }),
    )
    const styles = await fetchStyles()
    expect(styles.Default.default.name).toBe('Default')
  })

  it('generateStory throws detail on failure', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({ detail: 'Text input is required' }),
      }),
    )
    await expect(generateStory('')).rejects.toThrow('Text input is required')
  })
})
