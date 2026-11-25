
import { TextEffect } from '@/components/core/text-effect'
import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import {
  ArrowDown,
  ArrowRight,
  Search,
  ShieldCheck,
  MapPin,
} from 'lucide-react'
import { motion } from 'motion/react'

const sectionVariants = {
  hidden: {},
  visible: {
    transition: {
      staggerChildren: 0.15,
      delayChildren: 0.2,
    },
  },
}

const driftUp = {
  hidden: {
    opacity: 0,
    y: 20,
    filter: 'blur(8px)',
  },
  visible: {
    opacity: 1,
    y: 0,
    filter: 'blur(0px)',
    transition: { duration: 0.7 },
  },
}

const imageVariants = {
  hidden: { opacity: 0, scale: 1.08 },
  visible: {
    opacity: 1,
    scale: 1,
    transition: { duration: 1.2 },
  },
}

export default function Hero17({
  eyebrow = 'GOVERNMENT SCHEMES ACROSS INDIA',
  headingLine1 = 'Find the Support',
  headingHighlight = 'You Deserve.',
  headingLine2 = 'Discover. Understand. Connect.',
  description = 'Explore Central and State Government schemes, understand eligibility, check required documents and find official application guidance — all in one place.',
  primaryCtaLabel = 'Explore Schemes',
  secondaryCtaLabel = 'How It Works',
  backgroundImage = 'https://assets.watermelon.sh/hero-17-bg.avif',
}) {
  const [search, setSearch] = useState('')
  const navigate = useNavigate()

  function handleSearch(event) {
    event.preventDefault()
    const query = search.trim()

    if (query) {
      navigate(`/services?search=${encodeURIComponent(query)}`)
    } else {
      navigate('/services')
    }
  }

  return (
    <section className="relative isolate min-h-[680px] overflow-hidden bg-[#f0f7f2] font-sans text-slate-900">

      {/* BACKGROUND */}
      <div className="absolute inset-0 -z-10 overflow-hidden bg-gradient-to-br from-[#edf8f1] via-[#f8faf5] to-[#dcefe5]" />

      {backgroundImage && (
        <motion.img
          variants={imageVariants}
          initial="hidden"
          animate="visible"
          src={backgroundImage}
          alt=""
          className="absolute inset-0 -z-10 h-full w-full object-cover opacity-20"
        />
      )}

      <div className="pointer-events-none absolute -right-32 -top-40 -z-10 h-[500px] w-[500px] rounded-full border border-emerald-900/10" />

      <div className="pointer-events-none absolute -right-10 -top-20 -z-10 h-[340px] w-[340px] rounded-full border border-emerald-900/10" />

      <div className="pointer-events-none absolute -bottom-64 -left-32 -z-10 h-[500px] w-[500px] rounded-full bg-emerald-100/60 blur-3xl" />

      <motion.div
        className="relative mx-auto flex min-h-[680px] w-full max-w-7xl flex-col items-center px-6 pb-10 pt-24 text-center sm:px-10 sm:pt-28 lg:px-16"
        initial="hidden"
        animate="visible"
        variants={sectionVariants}
      >

        {/* EYEBROW */}
        <motion.div
          variants={driftUp}
          className="inline-flex min-h-9 items-center justify-center gap-2 rounded-full border border-emerald-800/10 bg-white/70 px-4 text-xs font-semibold tracking-[0.12em] text-emerald-800 shadow-sm backdrop-blur-md"
        >
          <MapPin className="size-3.5" />
          {eyebrow}
        </motion.div>

        {/* MAIN HEADING */}
        <motion.h1
          variants={driftUp}
          className="mt-8 max-w-5xl text-[clamp(2.8rem,6vw,5.4rem)] leading-[1.08] font-semibold tracking-tight text-balance text-slate-900"
        >
          {headingLine1}
          <br />

          <span className="text-emerald-700">
            <TextEffect per="char" preset="fade">
              {headingHighlight}
            </TextEffect>
          </span>
        </motion.h1>

        {/* DESCRIPTION */}
        <motion.p
          variants={driftUp}
          className="mt-6 max-w-2xl text-base leading-7 text-pretty text-slate-600 sm:text-lg"
        >
          {description}
        </motion.p>

        {/* SEARCH */}
        <motion.form
          variants={driftUp}
          onSubmit={handleSearch}
          className="mt-9 flex w-full max-w-2xl flex-col gap-2 rounded-2xl border border-white bg-white p-2 shadow-[0_15px_50px_rgba(15,70,45,0.12)] sm:flex-row sm:items-center"
        >
          <div className="flex min-w-0 flex-1 items-center gap-3 px-3">
            <Search className="size-5 shrink-0 text-emerald-700" />

            <input
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search scholarships, pensions, housing..."
              aria-label="Search government schemes"
              className="h-12 w-full min-w-0 border-0 bg-transparent text-sm text-slate-800 outline-none placeholder:text-slate-400 focus:ring-0"
            />
          </div>

          <button
            type="submit"
            className="inline-flex min-h-12 items-center justify-center gap-2 rounded-xl bg-emerald-700 px-7 text-sm font-semibold text-white transition hover:bg-emerald-800 active:scale-[0.98]"
          >
            Search Schemes
            <ArrowRight className="size-4" />
          </button>
        </motion.form>

        {/* ACTIONS */}
        <motion.div
          variants={driftUp}
          className="mt-6 flex flex-wrap items-center justify-center gap-4"
        >
          <Link
            to="/services"
            className="inline-flex min-h-12 items-center justify-center gap-2 rounded-xl bg-emerald-700 px-6 text-sm font-semibold text-white shadow-lg shadow-emerald-900/10 transition hover:-translate-y-0.5 hover:bg-emerald-800"
          >
            {primaryCtaLabel}
            <ArrowRight className="size-4" />
          </Link>

          <a
            href="#how-it-works"
            className="inline-flex min-h-12 items-center justify-center gap-2 rounded-xl border border-emerald-800/15 bg-white/70 px-6 text-sm font-semibold text-emerald-900 transition hover:bg-white"
          >
            {secondaryCtaLabel}
            <ArrowDown className="size-4" />
          </a>
        </motion.div>

        {/* TRUST POINTS */}
        <motion.div
          variants={driftUp}
          className="mt-9 flex flex-wrap items-center justify-center gap-x-7 gap-y-3 text-xs font-medium text-slate-600 sm:text-sm"
        >
          <span className="inline-flex items-center gap-2">
            <ShieldCheck className="size-4 text-emerald-700" />
            Easy-to-understand information
          </span>

          <span className="inline-flex items-center gap-2">
            <MapPin className="size-4 text-emerald-700" />
            Central and State Government schemes
          </span>
        </motion.div>

        {/* SCROLL INDICATOR */}
        <motion.a
          variants={driftUp}
          href="#categories"
          className="mt-auto flex flex-col items-center gap-2 pt-12 text-xs font-medium text-emerald-800/70 transition hover:text-emerald-900"
        >
          <span>Explore categories</span>
          <ArrowDown className="size-4 animate-bounce" />
        </motion.a>

      </motion.div>
    </section>
  )
}
