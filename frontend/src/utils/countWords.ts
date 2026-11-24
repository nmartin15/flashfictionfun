/** Count whitespace-separated words in text. */
export function countWords(text: string): number {
  const trimmed = text.trim()
  if (!trimmed) return 0
  return trimmed.split(/\s+/).filter((w) => w.length > 0).length
}
