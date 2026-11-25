
import { motion } from 'motion/react'

export function TextEffect({
  children,
  per = 'char',
  preset = 'fade',
  className = '',
}) {
  const text = String(children ?? '')

  const characters =
    per === 'word'
      ? text.split(/(\s+)/)
      : Array.from(text)

  const animation =
    preset === 'fade'
      ? {
          hidden: { opacity: 0 },
          visible: { opacity: 1 },
        }
      : {
          hidden: { opacity: 0, y: 10 },
          visible: { opacity: 1, y: 0 },
        }

  return (
    <motion.span
      className={`inline-block ${className}`}
      initial="hidden"
      animate="visible"
      transition={{
        staggerChildren: 0.035,
        delayChildren: 0.15,
      }}
      aria-label={text}
    >
      {characters.map((character, index) => (
        <motion.span
          key={`${index}-${character}`}
          variants={animation}
          transition={{ duration: 0.3 }}
          className="inline-block"
          aria-hidden="true"
        >
          {character === ' ' ? '\u00A0' : character}
        </motion.span>
      ))}
    </motion.span>
  )
}

