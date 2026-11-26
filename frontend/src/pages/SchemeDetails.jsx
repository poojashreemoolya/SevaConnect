
import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';

import {
  ArrowUpRight,
  ShieldAlert,
  FileText,
  CheckCircle2,
} from 'lucide-react';

import { getSchemeById } from '../services/schemeAPI';
import GoBackButton from '../components/GoBackButton';
import Navbar from '../components/Navbar';

import './SchemeDetails.css';


// --------------------------------------------------
// FORMAT SCHEME ITEMS
// --------------------------------------------------

function getItemText(item) {
  if (typeof item === 'string') {
    return item;
  }

  if (item === null || item === undefined) {
    return '';
  }

  if (typeof item !== 'object') {
    return String(item);
  }

  return (
    item.description ||
    item.instructions ||
    item.text ||
    item.document_name ||
    item.name ||
    item.title ||
    JSON.stringify(item)
  );
}


// --------------------------------------------------
// REUSABLE DETAIL SECTION
// --------------------------------------------------

function DetailSection({ title, items, icon: Icon }) {
  if (!Array.isArray(items) || items.length === 0) {
    return null;
  }

  const isApplicationProcess = title === 'Application Process';

  return (
    <section className="scheme-detail-section">

      <h2>
        {Icon && <Icon size={19} />}
        {title}
      </h2>

      {isApplicationProcess ? (

        <ol>
          {items.map((item, index) => {
            const stepNumber =
              item &&
              typeof item === 'object' &&
              Number.isInteger(Number(item.step_number))
                ? Number(item.step_number)
                : index + 1;

            const stepTitle =
              item && typeof item === 'object'
                ? item.title
                : null;

            return (
              <li key={index} value={stepNumber}>

                {stepTitle && stepTitle.trim() && (
                  <strong>{stepTitle}</strong>
                )}

                <span>{getItemText(item)}</span>

              </li>
            );
          })}
        </ol>

      ) : (

        <ul>
          {items.map((item, index) => (
            <li key={index}>
              {getItemText(item)}
            </li>
          ))}
        </ul>

      )}

    </section>
  );
}

function SchemeDocuments({ documents, fallbackDocuments }) {
  const structured = Array.isArray(documents) && documents.length > 0;

  const supporting = structured
    ? documents.filter(d => d.document_category === 'supporting')
    : [];

  const conditional = structured
    ? documents.filter(d => d.document_category === 'conditional')
    : [];

  const additional = structured
    ? documents.filter(d => d.document_category === 'additional_mention')
    : [];

  function renderDocumentList(items, category) {
    if (!items.length) return null;

    return (
      <section className="scheme-document-group">
        <ul>
          {items.map(item => (
            <li key={item.id}>
              <strong>{item.document_name}</strong>

              {category === 'conditional' && item.conditions && (
                <p className="scheme-document-note">
                  <strong>When applicable:</strong> {item.conditions}
                </p>
              )}

              {category === 'additional_mention' && item.notes && (
                <p className="scheme-document-note">
                  {item.notes}
                </p>
              )}

              <span className="scheme-document-status">
                Pending official verification
              </span>
            </li>
          ))}
        </ul>
      </section>
    );
  }

  if (!structured) {
    return (
      <DetailSection
        title="Documents Required"
        items={fallbackDocuments}
        icon={FileText}
      />
    );
  }

  return (
    <section className="scheme-detail-section scheme-documents-section">
      <h2>
        <FileText size={19} />
        Documents and Supporting Information
      </h2>

      <p className="scheme-section-caution">
        These entries are extracted from available scheme records.
        They have not all been independently verified against current
        official guidelines. Confirm the latest requirements before applying.
      </p>

      {supporting.length > 0 && (
        <>
          <h3>Supporting Documents Listed in the Source</h3>
          {renderDocumentList(supporting, 'supporting')}
        </>
      )}

      {conditional.length > 0 && (
        <>
          <h3>Conditionally Required Documents</h3>
          {renderDocumentList(conditional, 'conditional')}
        </>
      )}

      {additional.length > 0 && (
        <>
          <h3>Other Documents Mentioned in Sources</h3>
          {renderDocumentList(additional, 'additional_mention')}
        </>
      )}
    </section>
  );
}



// --------------------------------------------------
// MAIN SCHEME DETAILS PAGE
// --------------------------------------------------

function SchemeDetails() {
  const { id } = useParams();

  const [scheme, setScheme] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');


  // ------------------------------------------------
  // LOAD SCHEME
  // ------------------------------------------------

  useEffect(() => {
    let active = true;

    async function loadScheme() {
      setLoading(true);
      setError('');

      try {
        const data = await getSchemeById(id);

        if (active) {
          setScheme(data);
        }

      } catch (err) {
        if (active) {
          setError(
            err.message || 'Unable to load scheme details.'
          );
        }

      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadScheme();

    return () => {
      active = false;
    };

  }, [id]);


  // ------------------------------------------------
  // LOADING STATE
  // ------------------------------------------------

  if (loading) {
    return (
      <>
        <Navbar />

        <main className="scheme-details-page">
          <div className="scheme-details-container">

            <GoBackButton fallback="/schemes" />

            <p className="scheme-details-message">
              Loading scheme details...
            </p>

          </div>
        </main>
      </>
    );
  }


  // ------------------------------------------------
  // ERROR STATE
  // ------------------------------------------------

  if (error || !scheme) {
    return (
      <>
        <Navbar />

        <main className="scheme-details-page">
          <div className="scheme-details-container">

            <GoBackButton fallback="/schemes" />

            <div className="scheme-details-message scheme-details-error">

              <h2>Unable to display this scheme</h2>

              <p>
                {error ||
                  'The requested scheme could not be found.'}
              </p>

              <Link to="/schemes">
                Return to scheme directory
              </Link>

            </div>

          </div>
        </main>
      </>
    );
  }


  // ------------------------------------------------
  // EXTRACTION AND CLEANING WARNINGS
  // ------------------------------------------------

  const warnings = [
    ...(Array.isArray(scheme.extraction_warnings)
      ? scheme.extraction_warnings
      : []),

    ...(Array.isArray(scheme.cleaning_warnings)
      ? scheme.cleaning_warnings
      : []),
  ];


  // ------------------------------------------------
  // VALIDATE OFFICIAL SOURCE URL
  // ------------------------------------------------

  const isValidOfficialUrl =
    typeof scheme.official_source_url === 'string' &&
    /^https?:\/\//i.test(scheme.official_source_url);


  // ------------------------------------------------
  // SCHEME DETAILS PAGE
  // ------------------------------------------------

  return (
    <>
      <Navbar />

      <main className="scheme-details-page">

        <div className="scheme-details-container">

          <GoBackButton fallback="/schemes" />


          {/* Scheme Header */}

          <header className="scheme-details-header">

            <span className="scheme-details-eyebrow">
              SEVACONNECT · SCHEME INFORMATION
            </span>

            <div className="scheme-details-tags">

              <span>
                {scheme.state || 'State not specified'}
              </span>

              <span className="scheme-details-pending">
                Pending official verification
              </span>

            </div>

            <h1>{scheme.scheme_name}</h1>

            <p className="scheme-details-description">
              {scheme.description ||
                'A detailed description is not available in this extracted record.'}
            </p>

          </header>


          {/* Verification Warning */}

          <div className="scheme-details-warning">

            <ShieldAlert size={22} />

            <div>

              <strong>
                Please verify before relying on this information
              </strong>

              <p>
                This record is pending official verification.
                Scheme rules, eligibility, benefits, documents and
                application procedures may change. Confirm the latest
                details with the relevant government department or
                official portal.
              </p>

            </div>

          </div>


          {/* Scheme Information */}

          <div className="scheme-details-content">


            {/* Benefits */}

            <DetailSection
              title="Benefits"
              items={scheme.benefits}
              icon={CheckCircle2}
            />


            {/* Eligibility */}

            <DetailSection
              title="Eligibility"
              items={scheme.eligibility}
              icon={FileText}
            />


            {/* Exclusions */}

            {Array.isArray(scheme.exclusions) &&
              scheme.exclusions.length > 0 && (

                <section className="scheme-detail-section scheme-exclusions-section">

                  <h2>
                    Exclusions mentioned in the source
                  </h2>

                  <p className="scheme-section-caution">
                    These are extracted source statements, not
                    confirmed current exclusion rules. Check them
                    against the latest official guidelines.
                  </p>

                  <ul>
                    {scheme.exclusions.map((item, index) => (
                      <li key={index}>
                        {getItemText(item)}
                      </li>
                    ))}
                  </ul>

                </section>
              )}


            {/* Application Process */}

            <DetailSection
              title="Application Process"
              items={scheme.application_process}
              icon={FileText}
            />


           {/* Structured Scheme Documents */}

<SchemeDocuments
  documents={scheme.scheme_documents}
  fallbackDocuments={scheme.documents_required}
/>


            {/* FAQs */}

            {Array.isArray(scheme.faqs) &&
              scheme.faqs.length > 0 && (

                <section className="scheme-detail-section">

                  <h2>
                    Frequently Asked Questions
                  </h2>

                  <div className="scheme-faq-list">

                    {scheme.faqs.map((faq, index) => (

                      <article
                        className="scheme-faq-item"
                        key={index}
                      >

                        {typeof faq === 'string' ? (

                          <p>{faq}</p>

                        ) : faq && typeof faq === 'object' ? (

                          <>

                            {faq.question && (
                              <h3>{faq.question}</h3>
                            )}

                            {faq.answer && (
                              <p>{faq.answer}</p>
                            )}

                            {!faq.question && !faq.answer && (
                              <p>{getItemText(faq)}</p>
                            )}

                          </>

                        ) : (

                          <p>{String(faq ?? '')}</p>

                        )}

                      </article>

                    ))}

                  </div>

                </section>
              )}


            {/* Extraction and Cleaning Warnings */}

            {warnings.length > 0 && (

              <section className="scheme-detail-section scheme-source-warning">

                <h2>
                  Extraction and cleaning notes
                </h2>

                <p>
                  The source text may contain incomplete, unclear
                  or incorrectly extracted information. These
                  notes are retained for transparency.
                </p>

                <ul>

                  {warnings.map((warning, index) => (
                    <li key={index}>
                      {getItemText(warning)}
                    </li>
                  ))}

                </ul>

              </section>
            )}


            {/* Manual Review Note */}

            {scheme.manual_review_note && (

              <section className="scheme-detail-section">

                <h2>Review note</h2>

                <p>
                  {scheme.manual_review_note}
                </p>

              </section>
            )}


            {/* Sources and References */}

            <section className="scheme-detail-section scheme-sources">

              <h2>Sources and References</h2>

              {isValidOfficialUrl ? (

                <a
                  href={scheme.official_source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                >

                  Visit official scheme source

                  <ArrowUpRight size={16} />

                </a>

              ) : (

                <p>
                  No official source link is currently available
                  in this record.
                </p>

              )}


              {scheme.sources_and_references && (

                <p className="scheme-source-reference">
                  {scheme.sources_and_references}
                </p>

              )}


              {scheme.source_dataset && (

                <p className="scheme-source-reference">
                  Dataset: {scheme.source_dataset}
                </p>

              )}


              {scheme.source_file && (

                <p className="scheme-source-reference">
                  Source record: {scheme.source_file}
                </p>

              )}

            </section>

          </div>


          {/* Footer Note */}

          <div className="scheme-details-footer-note">

            SevaConnect helps users discover scheme information.
            Applications must be made through the relevant official
            government channels.

          </div>

        </div>

      </main>
    </>
  );
}

export default SchemeDetails;
