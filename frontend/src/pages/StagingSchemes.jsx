
import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Search, ChevronLeft, ChevronRight, ShieldAlert } from 'lucide-react'

import Navbar from '../components/Navbar'
import GoBackButton from '../components/GoBackButton'
import { getStagingSchemes } from '../services/schemeAPI'

import './StagingSchemes.css'

const categories = [
  { value: '', label: 'All Categories' },
  { value: 'agriculture', label: 'Agriculture' },
  { value: 'education', label: 'Education' },
  { value: 'women_child', label: 'Women & Child Welfare' },
  { value: 'pension', label: 'Pension' },
  { value: 'health', label: 'Health' },
  { value: 'housing', label: 'Housing' },
  { value: 'disability', label: 'Disability' },
  { value: 'other', label: 'Other' },
]

function formatCategory(category) {
  if (!category) return 'Other'

  return category
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase())
}

function getJurisdictionLabel(jurisdictions) {
  if (!Array.isArray(jurisdictions) || jurisdictions.length === 0) {
    return 'Jurisdiction unspecified'
  }

  if (jurisdictions.includes('All')) {
    return 'Nationwide indicated'
  }

  return jurisdictions.join(', ')
}

function StagingSchemes() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()

  const [schemes, setSchemes] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [search, setSearch] = useState(searchParams.get('search') || '')
  const [category, setCategory] = useState('')
  const [state, setState] = useState('')
  const [page, setPage] = useState(1)

  const [pagination, setPagination] = useState({
    total: 0,
    total_pages: 1,
    page: 1,
  })

  useEffect(() => {
    const timer = setTimeout(() => {
      loadSchemes()
    }, 300)

    return () => clearTimeout(timer)
  }, [search, category, state, page])

  async function loadSchemes() {
    try {
      setLoading(true)
      setError('')

      const result = await getStagingSchemes({
        search,
        category,
        state,
        page,
        limit: 24,
      })

      setSchemes(result.data || [])
      setPagination({
        total: result.total || 0,
        total_pages: result.total_pages || 1,
        page: result.page || 1,
      })
    } catch (err) {
      setError(err.message || 'Unable to load imported schemes.')
      setSchemes([])
    } finally {
      setLoading(false)
    }
  }

  function handleSearchChange(value) {
    setSearch(value)
    setPage(1)

    const nextParams = new URLSearchParams(searchParams)

    if (value.trim()) {
      nextParams.set('search', value)
    } else {
      nextParams.delete('search')
    }

    setSearchParams(nextParams, { replace: true })
  }

  function handleCategoryChange(value) {
    setCategory(value)
    setPage(1)
  }

  function handleStateChange(value) {
    setState(value)
    setPage(1)
  }

  function openScheme(id) {
    navigate(`/staging-schemes/${id}`)
  }

  return (
    <div className="staging-page">
      <Navbar />

      <main className="staging-container">
        <div className="staging-back">
          <GoBackButton fallback="/services" />
        </div>

        <section className="staging-heading">
          <span className="staging-eyebrow">SCHEME DISCOVERY</span>
          <h1>Explore Government Schemes</h1>
          <p>
            Discover schemes from Central and State Government sources.
            Explore their benefits, eligibility requirements and application
            information.
          </p>
        </section>

        <div className="staging-notice">
          <ShieldAlert size={22} />
          <div>
            <strong>Imported records under review</strong>
            <p>
              These records have been imported from an external dataset and
              have not yet been independently verified. Check the relevant
              government source before relying on any information.
            </p>
          </div>
        </div>

        <section className="staging-filters">
          <div className="staging-search">
            <Search size={20} />
            <input
              type="text"
              placeholder="Search schemes, departments or benefits..."
              value={search}
              onChange={(event) => handleSearchChange(event.target.value)}
            />
          </div>

          <select
            value={category}
            onChange={(event) => handleCategoryChange(event.target.value)}
            aria-label="Filter by category"
          >
            {categories.map((item) => (
              <option key={item.value} value={item.value}>
                {item.label}
              </option>
            ))}
          </select>

          <select
            value={state}
            onChange={(event) => handleStateChange(event.target.value)}
            aria-label="Filter by state"
          >
            <option value="">All States / Territories</option>
            <option value="Karnataka">Karnataka</option>
            <option value="Andhra Pradesh">Andhra Pradesh</option>
            <option value="Telangana">Telangana</option>
            <option value="Tamil Nadu">Tamil Nadu</option>
            <option value="Kerala">Kerala</option>
            <option value="Maharashtra">Maharashtra</option>
            <option value="Delhi">Delhi</option>
            <option value="Uttar Pradesh">Uttar Pradesh</option>
            <option value="West Bengal">West Bengal</option>
            <option value="Rajasthan">Rajasthan</option>
          </select>
        </section>

        <div className="staging-results-heading">
          <h2>Available Schemes</h2>
          {!loading && (
            <span>{pagination.total} records found</span>
          )}
        </div>

        {loading && (
          <div className="staging-message">
            <div className="staging-loader" />
            <p>Loading schemes...</p>
          </div>
        )}

        {!loading && error && (
          <div className="staging-error">
            <p>{error}</p>
            <button onClick={loadSchemes}>Try Again</button>
          </div>
        )}

        {!loading && !error && schemes.length === 0 && (
          <div className="staging-empty">
            <h3>No schemes found</h3>
            <p>Try changing your search or filters.</p>
          </div>
        )}

        {!loading && !error && schemes.length > 0 && (
          <>
            <section className="staging-grid">
              {schemes.map((scheme) => (
                <article
                  className="staging-card"
                  key={scheme.id}
                  onClick={() => openScheme(scheme.id)}
                  onKeyDown={(event) => {
                    if (event.key === 'Enter') openScheme(scheme.id)
                  }}
                  role="button"
                  tabIndex={0}
                >
                  <div className="staging-card-top">
                    <span className="staging-category">
                      {formatCategory(scheme.scheme_category)}
                    </span>
                    <span className="staging-status">
                      Under review
                    </span>
                  </div>

                  <h3>{scheme.scheme_name}</h3>

                  <p className="staging-authority">
                    {scheme.issuing_authority || 'Issuing authority not specified'}
                  </p>

                  <p className="staging-benefit">
                    {scheme.benefit_summary ||
                      'Benefit information is not available in this record.'}
                  </p>

                  <div className="staging-jurisdiction">
                    <span>Coverage</span>
                    <strong>
                      {getJurisdictionLabel(scheme.jurisdictions)}
                    </strong>
                  </div>

                  <div className="staging-card-footer">
                    <span>View scheme details</span>
                    <span aria-hidden="true">→</span>
                  </div>
                </article>
              ))}
            </section>

            <div className="staging-pagination">
              <button
                onClick={() => setPage((current) => Math.max(1, current - 1))}
                disabled={page <= 1}
              >
                <ChevronLeft size={18} />
                Previous
              </button>

              <span>
                Page {pagination.page} of {pagination.total_pages}
              </span>

              <button
                onClick={() =>
                  setPage((current) =>
                    Math.min(pagination.total_pages, current + 1)
                  )
                }
                disabled={page >= pagination.total_pages}
              >
                Next
                <ChevronRight size={18} />
              </button>
            </div>
          </>
        )}
      </main>
    </div>
  )
}

export default StagingSchemes
