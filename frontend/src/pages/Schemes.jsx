import { useEffect, useMemo, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Search, ShieldAlert, ArrowRight } from 'lucide-react';
import { getSchemes } from '../services/schemeAPI';
import GoBackButton from '../components/GoBackButton';
import './Schemes.css';

function Schemes() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  const [schemes, setSchemes] = useState([]);
  const [search, setSearch] = useState(() => searchParams.get('search') || '');
  const [state, setState] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [retryCount, setRetryCount] = useState(0);

  useEffect(() => {
    let active = true;

    async function loadSchemes() {
      setLoading(true);
      setError('');

      try {
        const data = await getSchemes({ search, state });

        if (active) {
          setSchemes(Array.isArray(data) ? data : []);
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Unable to load schemes.');
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadSchemes();

    return () => {
      active = false;
    };
  }, [search, state, retryCount]);

  const stateOptions = useMemo(() => {
    return [...new Set(
      schemes
        .map(scheme => scheme.state)
        .filter(Boolean)
    )].sort();
  }, [schemes]);

  return (
    <main className="scheme-directory">
      <div className="scheme-directory-inner">
        <GoBackButton fallback="/" />

        <header className="scheme-directory-header">
          <p className="scheme-eyebrow">SEVACONNECT · SCHEME DIRECTORY</p>
          <h1>Discover Government Schemes</h1>
          <p>
            Explore available scheme information, understand the requirements
            and find the official sources for further guidance.
          </p>
        </header>

        <div className="scheme-verification-notice" role="status">
          <ShieldAlert size={21} />
          <p>
            <strong>Information under review:</strong> The imported scheme
            records are pending official verification. Please confirm current
            eligibility, benefits and application details with the relevant
            government department before acting on this information.
          </p>
        </div>

        <section className="scheme-directory-controls">
          <label className="scheme-search-box">
            <Search size={19} />
            <input
              type="search"
              placeholder="Search by scheme name or keyword..."
              value={search}
              onChange={event => setSearch(event.target.value)}
            />
          </label>

          <label className="scheme-state-filter">
            <span>State</span>
            <select
              value={state}
              onChange={event => setState(event.target.value)}
            >
              <option value="">All States</option>
              {stateOptions.map(item => (
                <option value={item} key={item}>{item}</option>
              ))}
            </select>
          </label>
        </section>

        <div className="scheme-results-heading">
          <div>
            <h2>Available Scheme Records</h2>
            <p>
              {loading ? 'Loading scheme information...' : `${schemes.length} records found`}
            </p>
          </div>
        </div>

        {loading && (
          <div className="scheme-directory-message">
            Loading scheme information...
          </div>
        )}

        {!loading && error && (
          <div className="scheme-directory-message scheme-directory-error">
            <p>{error}</p>
            <button onClick={() => setRetryCount(current => current + 1)}>
              Try again
            </button>
          </div>
        )}

        {!loading && !error && schemes.length === 0 && (
          <div className="scheme-directory-message">
            <h3>No matching schemes found</h3>
            <p>Try another keyword or select All States.</p>
            <button onClick={() => {
              setSearch('');
              setState('');
            }}>
              Clear filters
            </button>
          </div>
        )}

        {!loading && !error && schemes.length > 0 && (
          <div className="scheme-directory-grid">
            {schemes.map(scheme => (
              <article className="directory-scheme-card" key={scheme.id}>
                <div className="directory-scheme-card-top">
                  <span className="directory-scheme-state">
                    {scheme.state || 'State not specified'}
                  </span>
                  <span className="directory-pending-label">
                    Pending verification
                  </span>
                </div>

                <h3>{scheme.scheme_name}</h3>



                <button
                  type="button"
                  onClick={() => navigate(`/schemes/${scheme.id}`)}
                >
                  View Scheme Details <ArrowRight size={16} />
                </button>
              </article>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}

export default Schemes;



