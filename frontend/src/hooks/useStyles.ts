import { useCallback, useEffect, useState } from 'react'
import { fetchStyles, type StylesGrouped } from '../api'

const PREFERRED_CATEGORY = 'Default'
const PREFERRED_STYLE = 'default'

function pickDefaults(data: StylesGrouped): { category: string; style: string } {
  if (data[PREFERRED_CATEGORY]?.[PREFERRED_STYLE]) {
    return { category: PREFERRED_CATEGORY, style: PREFERRED_STYLE }
  }
  if (data[PREFERRED_CATEGORY]) {
    const first = Object.keys(data[PREFERRED_CATEGORY])[0]
    if (first) return { category: PREFERRED_CATEGORY, style: first }
  }
  // Prefer anything that isn't Form Styles
  for (const category of Object.keys(data)) {
    if (category === 'Form Styles') continue
    const first = Object.keys(data[category] || {})[0]
    if (first) return { category, style: first }
  }
  const fallbackCategory = Object.keys(data)[0] || ''
  const fallbackStyle = Object.keys(data[fallbackCategory] || {})[0] || PREFERRED_STYLE
  return { category: fallbackCategory, style: fallbackStyle }
}

export function useStyles() {
  const [styles, setStyles] = useState<StylesGrouped>({})
  const [selectedCategory, setSelectedCategory] = useState(PREFERRED_CATEGORY)
  const [selectedStyle, setSelectedStyle] = useState(PREFERRED_STYLE)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const loadStyles = useCallback(async () => {
    setLoading(true)
    try {
      const data = await fetchStyles()
      setStyles(data)
      const { category, style } = pickDefaults(data)
      setSelectedCategory(category)
      setSelectedStyle(style)
      setError('')
    } catch {
      setError('Failed to load styles. Please try again later.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadStyles()
  }, [loadStyles])

  return {
    styles,
    selectedCategory,
    setSelectedCategory,
    selectedStyle,
    setSelectedStyle,
    error,
    loading,
  }
}
