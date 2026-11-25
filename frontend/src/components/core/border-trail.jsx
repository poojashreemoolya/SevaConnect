
import './border-trail.css'

export function BorderTrail({ size = 100, style = {} }) {
  return (
    <div
      className="border-trail"
      style={{
        '--trail-size': `${size}px`,
        ...style,
      }}
      aria-hidden="true"
    >
      <div className="border-trail-beam" />
    </div>
  )
}
