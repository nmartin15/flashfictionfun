import { describe, expect, it } from 'vitest'
import { countWords } from './countWords'

describe('countWords', () => {
  it('returns 0 for empty string', () => {
    expect(countWords('')).toBe(0)
    expect(countWords('   ')).toBe(0)
  })

  it('counts words', () => {
    expect(countWords('one two three')).toBe(3)
    expect(countWords('  spaced   words  ')).toBe(2)
  })
})
