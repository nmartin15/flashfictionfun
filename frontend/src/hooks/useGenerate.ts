import { useCallback, useEffect, useState } from 'react'
import { fetchHealth, generateStory } from '../api'
import { countWords } from '../utils/countWords'

export function useGenerate() {
  const [input, setInput] = useState('')
  const [story, setStory] = useState('')
  const [wordCount, setWordCount] = useState(0)
  const [maxWords, setMaxWords] = useState(500)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [llmAvailable, setLlmAvailable] = useState(false)
  const [useLlm, setUseLlm] = useState(true)
  const [usedLlm, setUsedLlm] = useState(false)

  useEffect(() => {
    void fetchHealth()
      .then((h) => {
        setLlmAvailable(Boolean(h.llm_available))
        if (!h.llm_available) {
          setUseLlm(false)
        }
      })
      .catch(() => setLlmAvailable(false))
  }, [])

  const handleGenerate = useCallback(
    async (style: string) => {
      if (!input.trim()) {
        setError('Please enter some text to generate a story')
        return
      }

      setLoading(true)
      setError('')

      try {
        const data = await generateStory(
          input,
          style,
          maxWords,
          llmAvailable ? useLlm : false,
        )
        setStory(data.story)
        setWordCount(data.word_count)
        setUsedLlm(Boolean(data.used_llm))
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Generation failed')
      } finally {
        setLoading(false)
      }
    },
    [input, maxWords, llmAvailable, useLlm],
  )

  const handleStoryChange = useCallback((newStory: string) => {
    setStory(newStory)
    setWordCount(countWords(newStory))
  }, [])

  const handleLoadStory = useCallback((loadedStory: string) => {
    setStory(loadedStory)
    setWordCount(countWords(loadedStory))
    setUsedLlm(false)
  }, [])

  return {
    input,
    setInput,
    story,
    wordCount,
    maxWords,
    setMaxWords,
    loading,
    error,
    setError,
    llmAvailable,
    useLlm,
    setUseLlm,
    usedLlm,
    handleGenerate,
    handleStoryChange,
    handleLoadStory,
  }
}
