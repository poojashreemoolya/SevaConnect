
import Hero17 from './components/ui/hero-17.jsx'
import Navbar from './components/Navbar'
import { BorderTrail } from './components/core/border-trail'
import TransitionPanelCard from './components/TransitionPanelCard'

import { useState, useEffect } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { motion } from 'motion/react'

import {
  ArrowRight,
  BookOpen,
  GraduationCap,
  House,
  Search,
  ShieldCheck,
  MapPin,
  FileCheck,
  Sprout,
  Landmark,
  BriefcaseBusiness,
  HeartPulse,
  Scale,
  Cpu,
  Briefcase,
  Trophy,
  Bus,
  Plane,
  Droplets,
  Baby,
} from 'lucide-react'

import './App.css'

// NAVIGATION LINKS
const navLinks = [
  ['Home', '/'],
  ['Explore Schemes', '/services'],
  ['About Us', '/#about'],
  ['Contact', '/#contact'],
]

// ALL 15 GOVERNMENT SCHEME CATEGORIES
const categories = [
  {
    title: 'Agriculture, Rural & Environment',
    icon: Sprout,
    count: 951,
  },
  {
    title: 'Banking, Financial Services and Insurance',
    icon: Landmark,
    count: 357,
  },
  {
    title: 'Business & Entrepreneurship',
    icon: BriefcaseBusiness,
    count: 833,
  },
  {
    title: 'Education & Learning',
    icon: GraduationCap,
    count: 1192,
  },
  {
    title: 'Health & Wellness',
    icon: HeartPulse,
    count: 298,
  },
  {
    title: 'Housing & Shelter',
    icon: House,
    count: 146,
  },
  {
    title: 'Public Safety, Law & Justice',
    icon: Scale,
    count: 35,
  },
  {
    title: 'Science, IT & Communications',
    icon: Cpu,
    count: 145,
  },
  {
    title: 'Skills & Employment',
    icon: Briefcase,
    count: 408,
  },
  {
    title: 'Social welfare & Empowerment',
    icon: ShieldCheck,
    count: 1531,
  },
  {
    title: 'Sports & Culture',
    icon: Trophy,
    count: 315,
  },
  {
    title: 'Transport & Infrastructure',
    icon: Bus,
    count: 144,
  },
  {
    title: 'Travel & Tourism',
    icon: Plane,
    count: 104,
  },
  {
    title: 'Utility & Sanitation',
    icon: Droplets,
    count: 60,
  },
  {
    title: 'Women and Child',
    icon: Baby,
    count: 483,
  },
]

// HOW IT WORKS
const steps = [
  {
    number: '01',
    title: 'Explore Schemes',
    description:
      'Browse Central and State Government schemes based on your needs.',
    icon: Search,
  },
  {
    number: '02',
    title: 'Understand Eligibility',
    description:
      'Read the eligibility conditions and required documents.',
    icon: FileCheck,
  },
  {
    number: '03',
    title: 'Follow Official Guidance',
    description:
      'Find application instructions and continue through official sources.',
    icon: BookOpen,
  },
]

// REUSABLE SCROLL REVEAL ANIMATION
const revealSection = {
  initial: { opacity: 0, y: 40 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: false, amount: 0.12 },
  transition: {
    duration: 0.8,
    ease: [0.22, 1, 0.36, 1],
  },
}

// HERO ENTRANCE ANIMATION
const heroVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 1,
      delay: 0.2,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

function App() {
  const [search, setSearch] = useState('')
  const [feedbackSubmitted, setFeedbackSubmitted] = useState(false)

  const navigate = useNavigate()
  const location = useLocation()

  // HANDLE HOMEPAGE SECTION NAVIGATION
  useEffect(() => {
    if (location.pathname === '/' && !location.hash) {
      window.scrollTo(0, 0)
      return
    }

    if (location.pathname === '/' && location.hash) {
      const sectionId = location.hash.substring(1)

      const timer = setTimeout(() => {
        document.getElementById(sectionId)?.scrollIntoView({
          behavior: 'smooth',
          block: 'start',
        })
      }, 100)

      return () => clearTimeout(timer)
    }
  }, [location.pathname, location.hash])

  // HOMEPAGE SEARCH
  function handleSearch(event) {
    event.preventDefault()

    const query = search.trim()

    if (query) {
      navigate(`/services?search=${encodeURIComponent(query)}`)
    } else {
      navigate('/services')
    }
  }

  // FEEDBACK FORM
  function handleFeedbackSubmit(event) {
    event.preventDefault()
    setFeedbackSubmitted(true)
    event.target.reset()
  }

  return (
    <div className="app">

      {/* REUSABLE NAVIGATION */}
      <Navbar />

      <main>

        {/* HERO */}
        <motion.div
          variants={heroVariants}
          initial="hidden"
          animate="visible"
        >
          <Hero17 />
        </motion.div>

        {/* CATEGORIES */}
        <motion.section
          className="sc-category-section"
          id="categories"
          {...revealSection}
        >
          <div className="sc-section-heading">
            <p className="section-tag">EXPLORE BY CATEGORY</p>

            <h2>Explore Government Schemes</h2>

            <p>
              Discover government schemes across different sectors
              and find opportunities relevant to you.
            </p>
          </div>

          <div className="sc-category-grid">
            {categories.map((category, index) => {
              const Icon = category.icon

              return (
                <motion.div
                  key={category.title}
                  className="sc-category-card"
                  initial={{ opacity: 0, y: 25 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: false, amount: 0.2 }}
                  transition={{
                    duration: 0.5,
                    delay: index * 0.05,
                    ease: [0.22, 1, 0.36, 1],
                  }}
                >
                  <Link
                    className="sc-category-link"
                    to={`/services?category=${encodeURIComponent(category.title)}`}
                  >
                    <div className="sc-category-icon">
                      <Icon size={30} strokeWidth={1.8} />
                    </div>

                    <h3>{category.title}</h3>
                  </Link>
                </motion.div>
              )
            })}
          </div>
        </motion.section>

        
        {/* HOW IT WORKS */}
        <motion.section
          className="sc-how-section"
          id="how-it-works"
          {...revealSection}
        >
          <div className="sc-section-heading">
            <p className="section-tag">A SIMPLE PROCESS</p>
            <h2>How SevaConnect Works</h2>
            <p>
              Finding information about government schemes
              doesn't have to be complicated.
            </p>
          </div>

          <TransitionPanelCard
            label="HOW IT WORKS"
            items={[
              {
                icon: Search,
                title: 'Explore Schemes',
                description:
                  'Browse Central and State Government schemes based on your needs and interests.',
              },
              {
                icon: FileCheck,
                title: 'Understand Eligibility',
                description:
                  'Read the eligibility conditions, required documents and other important requirements.',
              },
              {
                icon: BookOpen,
                title: 'Follow Official Guidance',
                description:
                  'Find application instructions and continue through the relevant official government sources.',
              },
            ]}
          />
        </motion.section>


        {/* INFORMATION BANNER */}
        <motion.section
          className="sc-guidance-section"
          {...revealSection}
        >
          <div className="sc-guidance-icon">
            <BookOpen size={32} />
          </div>

          <div>
            <p className="section-tag">KNOW BEFORE YOU APPLY</p>
            <h2>Understand the requirements first.</h2>
            <p>
              Check scheme eligibility, documents and application instructions
              before visiting the relevant government department or portal.
            </p>
          </div>

          <Link to="/services" className="sc-guidance-button">
            Browse Schemes <ArrowRight size={17} />
          </Link>
        </motion.section>

        
        {/* WHY SEVACONNECT */}
        <motion.section
          className="sc-why-section"
          {...revealSection}
        >
          <div className="sc-section-heading">
            <p className="section-tag">WHY SEVACONNECT?</p>
            <h2>Public Information, Made More Accessible.</h2>
            <p>
              Discover how SevaConnect makes government scheme
              information easier to explore and understand.
            </p>
          </div>

          <TransitionPanelCard
            label="WHY CHOOSE US"
            items={[
              {
                icon: Search,
                title: 'Easy Discovery',
                description:
                  'Find scheme information without searching through multiple websites. Explore relevant opportunities in one convenient platform.',
              },
              {
                icon: MapPin,
                title: 'Pan-India Coverage',
                description:
                  'Discover Central Government schemes and State Government programmes from across India.',
              },
              {
                icon: FileCheck,
                title: 'Clear Requirements',
                description:
                  'Understand eligibility conditions, required documents and important scheme details before proceeding.',
              },
              {
                icon: ShieldCheck,
                title: 'Official Guidance',
                description:
                  'Find links and instructions to continue through the relevant official government sources.',
              },
            ]}
          />
        </motion.section>


        
        {/* ABOUT */}
        <motion.section
          className="sc-about-section"
          id="about"
          {...revealSection}
        >
          <div className="sc-about-card">
            <BorderTrail size={450} />

            <div className="sc-about-content">
              <p className="section-tag">ABOUT SEVACONNECT</p>

              <h2>
                Simplifying Access to Government Schemes.
              </h2>

              <p>
                SevaConnect is an independent information platform that
                helps citizens across India discover Central and State
                Government schemes, understand eligibility criteria and
                find guidance on how and where to apply.
              </p>

              <p>
                From education and scholarships to agriculture, housing
                and welfare, we bring essential public information
                together in one accessible platform.
              </p>

              <div className="sc-disclaimer">
                <ShieldCheck size={22} />
                <p>
                  <strong>Important Notice:</strong> SevaConnect is not
                  an official government website. It does not process
                  applications or provide government services. Always
                  verify information through official government portals.
                </p>
              </div>
            </div>
          </div>
        </motion.section>


        {/* CONTACT */}
        <motion.section
          className="sc-contact-section"
          id="contact"
          {...revealSection}
        >
          <div className="sc-section-heading">
            <p className="section-tag">GET IN TOUCH</p>
            <h2>We'd Like to Hear From You.</h2>
            <p>
              Have a suggestion or found something that needs improvement?
              Share your feedback.
            </p>
          </div>

          <motion.form
            className="feedback-form"
            onSubmit={handleFeedbackSubmit}
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: false, amount: 0.15 }}
            transition={{ duration: 0.7 }}
          >
            <label htmlFor="feedback-name">Name</label>
            <input
              id="feedback-name"
              name="name"
              type="text"
              placeholder="Enter your name"
              required
            />

            <label htmlFor="feedback-email">Email</label>
            <input
              id="feedback-email"
              name="email"
              type="email"
              placeholder="Enter your email"
              required
            />

            <label htmlFor="feedback-message">Your feedback</label>
            <textarea
              id="feedback-message"
              name="message"
              rows="4"
              placeholder="Write your suggestions..."
              required
            />

            <button className="primary-button" type="submit">
              Submit Feedback <ArrowRight size={16} />
            </button>

            {feedbackSubmitted && (
              <p className="success-message">
                Thank you! This is a demo form. Your feedback has not been sent or stored.
              </p>
            )}

            <p className="demo-note">
              Demo only: this form does not currently send or store messages.
            </p>
          </motion.form>
        </motion.section>

      </main>

      {/* FOOTER */}
      <motion.footer
        className="sc-footer"
        initial={{ opacity: 0, y: 35 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: false, amount: 0.1 }}
        transition={{
          duration: 0.8,
          ease: [0.22, 1, 0.36, 1],
        }}
      >
        <div className="sc-footer-content">
          <div>
            <Link className="brand footer-brand" to="/">
              <span className="brand-icon">S</span>
              <span>SevaConnect</span>
            </Link>

            <p>
              Helping citizens across India discover government schemes
              and public-service information.
            </p>

            <p className="sc-footer-location">
              <MapPin size={15} /> Serving Citizens Across India
            </p>
          </div>

          <div>
            <h3>Quick Links</h3>
            {navLinks.map(([label, path]) => (
              <Link to={path} key={label}>
                {label}
              </Link>
            ))}
          </div>

          <div>
            <h3>Explore</h3>
            <Link to="/services">All Schemes & Services</Link>
            <Link to="/services?search=scholarship">Scholarships</Link>
            <Link to="/services?search=pension">Pension Schemes</Link>
          </div>
        </div>

        <p className="sc-footer-disclaimer">
          Independent information portal. Not an official government website.
        </p>

        <p className="sc-copyright">
          © 2026 SevaConnect. All rights reserved.
        </p>
      </motion.footer>

    </div>
  )
}

export default App
