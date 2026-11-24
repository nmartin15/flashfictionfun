import type { StylesGrouped } from '../api'
import './StyleSelector.css'

type StyleSelectorProps = {
  styles: StylesGrouped
  selectedCategory: string
  selectedStyle: string
  onCategoryChange: (category: string) => void
  onStyleChange: (style: string) => void
}

export default function StyleSelector({
  styles,
  selectedCategory,
  selectedStyle,
  onCategoryChange,
  onStyleChange,
}: StyleSelectorProps) {
  return (
    <div className="style-selector">
      <div className="style-group">
        <label htmlFor="category-select">Category</label>
        <select
          id="category-select"
          value={selectedCategory}
          onChange={(e) => {
            onCategoryChange(e.target.value)
            const firstStyle = Object.keys(styles[e.target.value] || {})[0]
            if (firstStyle) onStyleChange(firstStyle)
          }}
          className="style-dropdown"
        >
          {Object.keys(styles).map((category) => (
            <option key={category} value={category}>
              {category}
            </option>
          ))}
        </select>
      </div>
      <div className="style-group">
        <label htmlFor="style-select">Style</label>
        <select
          id="style-select"
          value={selectedStyle}
          onChange={(e) => onStyleChange(e.target.value)}
          className="style-dropdown"
          disabled={!selectedCategory || !styles[selectedCategory]}
        >
          {selectedCategory &&
            styles[selectedCategory] &&
            Object.entries(styles[selectedCategory]).map(([key, style]) => (
              <option key={key} value={key}>
                {style.name}
                {style.description ? ` — ${style.description}` : ''}
              </option>
            ))}
        </select>
      </div>
    </div>
  )
}
