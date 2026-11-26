
import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import {
  ArrowLeft,
  ExternalLink,
  ShieldAlert,
  FileText,
  Building2,
  MapPin,
  Info,
} from 'lucide-react'

import Navbar from '../components/Navbar'
import GoBackButton from '../components/GoBackButton'
import { getStagingSchemeById } from '../services/schemeAPI'

import './StagingSchemeDetails.css'

function formatLabel(value) {
  return String(value)
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase())
}

function formatValue(value) {
  if (value === null || value === undefined || value === '') {
    return 'Not specified'
  }

  if (typeof value === 'boolean') {
    return value ? 'Yes' : 'No'
  }

  if (Array.isArray(value)) {
    return value.length ? value.map(formatValue).join(', ') : 'Not specified'
  }

  if (typeof value === 'object') {
    return Object.entries(value)
      .map(([key, item]) => `${formatLabel(key)}: ${formatValue(item)}`)
      .join('; ')
  }

  return String(value)
}

function StagingSchemeDetails() {
  const { id } = useParams()
  const navigate = useNavigate()

  const [scheme, setScheme] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let isMounted = true

    async function loadScheme() {
      try {
        setLoading(true)
        setError('')

        const result = await getStagingSchemeById(id)

        if (isMounted) {
          setScheme(result)
        }
      } catch (err) {
        if (isMounted) {
          setError(err.message || 'Unable to load scheme details.')
        }
      } finally {
        if (isMounted) {
          setLoading(false)
        }
      }
    }

    loadScheme()

    return () => {
      isMounted = false
    }
  }, [id])

  const jurisdictions = Array.isArray(scheme?.jurisdictions)
    ? scheme.jurisdictions
    : []

  const eligibility =
    scheme?.eligibility &&
    typeof scheme.eligibility === 'object' &&
    !Array.isArray(scheme.eligibility)
      ? scheme.eligibility
      : {}

  const documents = Array.isArray(scheme?.documents)
    ? scheme.documents
    : []

  const sourceUrl = scheme?.application_url
  const isValidSourceUrl =
    typeof sourceUrl === 'string' &&
    /^https?:\/\//i.test(sourceUrl)

  function getCoverage() {
    if (jurisdictions.length === 0) {
      return 'Jurisdiction not specified in imported record'
    }

    if (jurisdictions.includes('All')) {
      return 'Nationwide coverage indicated in imported record'
    }

    return jurisdictions.join(', ')
  }

  if (loading) {
    return (
      <div className="staging-detail-page">
        <Navbar />
        <div className="staging-detail-loading">
          <div className="staging-loader" />
          <p>Loading scheme details...</p>
        </div>
      </div>
    )
  }

  if (error || !scheme) {
    return (
      <div className="staging-detail-page">
        <Navbar />
        <main className="staging-detail-container">
          <GoBackButton fallback="/staging-schemes" />
          <div className="staging-detail-error">
            <h2>Unable to load scheme</h2>
            <p>{error || 'The requested scheme could not be found.'}</p>
            <button onClick={() => navigate('/staging-schemes')}>
              Back to Schemes
            </button>
          </div>
        </main>
      </div>
    )
  }

  return (
    <div className="staging-detail-page">
      <Navbar />

      <main className="staging-detail-container">
        <div className="staging-detail-back">
          <GoBackButton fallback="/staging-schemes" />
        </div>

        <div className="staging-detail-header">
          <span className="staging-detail-category">
            {formatLabel(scheme.scheme_category || 'Other')}
          </span>

          <h1>{scheme.scheme_name || 'Scheme details'}</h1>

          <p className="staging-detail-authority">
            <Building2 size={17} />
            {scheme.issuing_authority || 'Issuing authority not specified'}
          </p>
        </div>

        <div className="staging-detail-warning">
          <ShieldAlert size={23} />
          <div>
            <strong>Important: This record is not verified</strong>
            <p>
              This scheme information was imported from an external dataset.
              SevaConnect has not independently confirmed its accuracy,
              current availability, eligibility conditions or application
              process. Please verify all details through the relevant
              government department before taking action.
            </p>
          </div>
        </div>

        <div className="staging-detail-layout">
          <div className="staging-detail-main">
            <section className="staging-detail-section">
              <h2>Scheme Overview</h2>

              <p className="staging-detail-description">
                {scheme.benefit_summary ||
                  'No scheme overview is available in this imported record.'}
              </p>

              {scheme.benefit_value_estimate && (
                <div className="staging-benefit-estimate">
                  <span>Benefit information in imported record</span>
                  <strong>{scheme.benefit_value_estimate}</strong>
                  <small>
                    This value has not been independently verified.
                  </small>
                </div>
              )}
            </section>

            <section className="staging-detail-section">
              <h2>Eligibility Information</h2>

              {Object.keys(eligibility).length > 0 ? (
                <div className="staging-detail-info-list">
                  {Object.entries(eligibility).map(([key, value]) => (
                    <div className="staging-detail-info-row" key={key}>
                      <span>{formatLabel(key)}</span>
                      <strong>{formatValue(value)}</strong>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="staging-detail-muted">
                  Eligibility information is not specified in this record.
                </p>
              )}

              <p className="staging-detail-footnote">
                These are imported eligibility details, not confirmed
                eligibility rules. Check the current official guidelines.
              </p>
            </section>

            <section className="staging-detail-section">
              <h2>
                <FileText size={20} />
                Required Documents
              </h2>

              {documents.length > 0 ? (
                <ul className="staging-document-list">
                  {documents.map((document, index) => (
                    <li key={`${document}-${index}`}>
                      <FileText size={17} />
                      {formatLabel(
                        typeof document === 'string'
                          ? document
                          : formatValue(document)
                      )}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="staging-detail-muted">
                  Required documents are not specified in this record.
                </p>
              )}
            </section>
          </div>

          <aside className="staging-detail-sidebar">
            <section className="staging-detail-section">
              <h2>Scheme Information</h2>

              <div className="staging-sidebar-item">
                <MapPin size={18} />
                <div>
                  <span>Jurisdiction</span>
                  <strong>{getCoverage()}</strong>
                </div>
              </div>

              <div className="staging-sidebar-item">
                <Building2 size={18} />
                <div>
                  <span>Issuing Authority</span>
                  <strong>
                    {scheme.issuing_authority || 'Not specified'}
                  </strong>
                </div>
              </div>

              <div className="staging-sidebar-item">
                <Info size={18} />
                <div>
                  <span>Verification Status</span>
                  <strong>
                    {formatLabel(scheme.verification_status || 'Pending')}
                  </strong>
                </div>
              </div>

              <div className="staging-sidebar-item">
                <Info size={18} />
                <div>
                  <span>Review Status</span>
                  <strong>
                    {formatLabel(scheme.review_status || 'Pending')}
                  </strong>
                </div>
              </div>
            </section>

            <section className="staging-detail-section staging-source-section">
              <h2>Source Information</h2>

              <p>
                The following link was supplied in the imported record.
                Verify that it is an authentic and current government source
                before relying on it.
              </p>

              {isValidSourceUrl ? (
                <a
                  href={sourceUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="staging-source-link"
                >
                  Visit supplied source
                  <ExternalLink size={17} />
                </a>
              ) : (
                <p className="staging-detail-muted">
                  No valid source link is available in this record.
                </p>
              )}
            </section>
          </aside>
        </div>

        <div className="staging-detail-bottom">
          <button
            onClick={() => navigate('/staging-schemes')}
            className="staging-back-button"
          >
            <ArrowLeft size={18} />
            Back to all schemes
          </button>
        </div>
      </main>
    </div>
  )
}

export default StagingSchemeDetails
