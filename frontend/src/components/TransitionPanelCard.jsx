
import { useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'

function TransitionPanelCard({ items, label }) {
  const [activeIndex, setActiveIndex] = useState(0)
  const [direction, setDirection] = useState(1)

  const handleChange = (newIndex) => {
    if (newIndex < 0 || newIndex >= items.length) return

    setDirection(newIndex > activeIndex ? 1 : -1)
    setActiveIndex(newIndex)
  }

  const activeItem = items[activeIndex]
  const Icon = activeItem.icon

  return (
    <div className="sc-transition-card">
      <div className="sc-transition-content">
        <AnimatePresence mode="wait" custom={direction}>
          <motion.div
            key={activeIndex}
            custom={direction}
            initial={{
              x: direction > 0 ? 100 : -100,
              opacity: 0,
            }}
            animate={{
              x: 0,
              opacity: 1,
            }}
            exit={{
              x: direction > 0 ? -100 : 100,
              opacity: 0,
            }}
            transition={{
              x: { type: 'spring', stiffness: 300, damping: 30 },
              opacity: { duration: 0.2 },
            }}
            className="sc-transition-slide"
          >
            <div className="sc-transition-slide-top">
              <span>{label}</span>
              <span className="sc-transition-count">
                {String(activeIndex + 1).padStart(2, '0')} / {String(items.length).padStart(2, '0')}
              </span>
            </div>

            {Icon && (
              <div className="sc-transition-icon">
                <Icon size={27} strokeWidth={1.8} />
              </div>
            )}

            <h3>{activeItem.title}</h3>
            <p>{activeItem.description}</p>
          </motion.div>
        </AnimatePresence>
      </div>

      <div className="sc-transition-footer">
        <div className="sc-transition-dots">
          {items.map((item, index) => (
            <button
              key={item.title}
              type="button"
              aria-label={`Go to slide ${index + 1}`}
              aria-current={activeIndex === index ? 'step' : undefined}
              className={activeIndex === index ? 'active' : ''}
              onClick={() => handleChange(index)}
            />
          ))}
        </div>

        <div className="sc-transition-buttons">
          <button
            type="button"
            onClick={() => handleChange(activeIndex - 1)}
            disabled={activeIndex === 0}
          >
            Previous
          </button>

          <button
            type="button"
            className="sc-transition-next"
            onClick={() =>
              handleChange(activeIndex === items.length - 1 ? 0 : activeIndex + 1)
            }
          >
            {activeIndex === items.length - 1 ? 'Start Again' : 'Next'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default TransitionPanelCard
