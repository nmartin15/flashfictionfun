import './Toast.css'

type ToastProps = {
  message: string
  tone?: 'success' | 'error' | 'info'
  onDismiss?: () => void
}

export default function Toast({ message, tone = 'info', onDismiss }: ToastProps) {
  if (!message) return null

  return (
    <div className={`toast toast-${tone}`} role="status">
      <span>{message}</span>
      {onDismiss && (
        <button type="button" className="toast-dismiss" onClick={onDismiss} aria-label="Dismiss">
          ×
        </button>
      )}
    </div>
  )
}
