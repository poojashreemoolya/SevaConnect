import Navbar from './Navbar';
import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import './GovernmentServices.css';
import { getServices } from '../services/api';
import { getSchemes } from '../services/schemeAPI';
import GoBackButton from '../components/GoBackButton';

const categories = [
  'Education & Scholarships',
  'Women & Child Welfare',
  'Agriculture',
  'Pension & Senior Citizens',
  'Housing',
  'Social Welfare',
  'Certificates',
  'Farmer Welfare',
  'Land Records',
  'Pensions',
  'Ration Card',
  'Scholarships'
];

const beneficiaryGroups = [
  'Students',
  'Women',
  'Farmers',
  'Senior Citizens',
  'Persons with Disabilities',
  'Children',
  'General Public'
];

const stateDistricts = {
  Karnataka: [
    'Bagalkot',
    'Ballari',
    'Belagavi',
    'Bengaluru Rural',
    'Bengaluru Urban',
    'Bidar',
    'Chamarajanagar',
    'Chikkaballapura',
    'Chikkamagaluru',
    'Chitradurga',
    'Dakshina Kannada',
    'Davanagere',
    'Dharwad',
    'Gadag',
    'Hassan',
    'Haveri',
    'Kalaburagi',
    'Kodagu',
    'Kolar',
    'Koppal',
    'Mandya',
    'Mysuru',
    'Raichur',
    'Ramanagara',
    'Shivamogga',
    'Tumakuru',
    'Udupi',
    'Uttara Kannada',
    'Vijayanagara',
    'Vijayapura',
    'Yadgir'
  ]
};

function getField(service, fieldNames) {
  for (const field of fieldNames) {
    const value = service?.[field];

    if (value !== undefined && value !== null && value !== '') {
      return Array.isArray(value) ? value.join(' ') : String(value);
    }
  }

  return '';
}

function matchesCategory(service, selectedCategory) {
  if (!selectedCategory) return true;

  const value = getField(service, ['category']).toLowerCase();

  const categoryKeywords = {
    'Education & Scholarships': ['education', 'scholarship', 'student'],
    'Women & Child Welfare': ['women', 'child', 'children'],
    Agriculture: ['agriculture', 'farmer'],
    'Pension & Senior Citizens': ['pension', 'senior'],
    Housing: ['housing', 'house'],
    'Social Welfare': ['social welfare', 'social'],
    Certificates: ['certificate'],
    'Farmer Welfare': ['farmer'],
    'Land Records': ['land record', 'land'],
    Pensions: ['pension'],
    'Ration Card': ['ration'],
    Scholarships: ['scholarship']
  };

  return (categoryKeywords[selectedCategory] || [selectedCategory.toLowerCase()])
    .some(keyword => value.includes(keyword));
}

function GovernmentServices() {
  const navigate = useNavigate();

  const [allServices, setAllServices] = useState([]);

  const [search, setSearch] = useState(
    () => new URLSearchParams(window.location.search).get('search') || ''
  );

  const [category, setCategory] = useState('');
  const [governmentLevel, setGovernmentLevel] = useState('');
  const [beneficiary, setBeneficiary] = useState('');
  const [state, setState] = useState('');
  const [district, setDistrict] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Fetch CSV services and PDF-extracted schemes together
  async function fetchServices() {
    setLoading(true);
    setError('');

    try {
      const [services, schemes] = await Promise.all([
        getServices(),
        getSchemes()
      ]);

      const combinedData = [
        ...(Array.isArray(services) ? services : []).map(service => ({
          ...service,
          recordType: 'service'
        })),

        ...(Array.isArray(schemes) ? schemes : []).map(scheme => ({
          ...scheme,
          name: scheme.scheme_name,
          category: scheme.category || '',
          description: scheme.description,
          eligibility: scheme.eligibility,
          state: scheme.state,
          recordType: 'scheme'
        }))
      ];

      setAllServices(combinedData);
      console.log('Services received:', services.length);
      console.log('Schemes received:', schemes.length);
      console.log('Combined records:', combinedData.length);
      console.log('Combined categories:', [...new Set(combinedData.map(item => item.category))]); 

    } catch (err) {
      console.error('Error loading schemes and services:', err);
      setError(
        'Unable to load schemes and services. Please check the backend connection.'
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchServices();
  }, []);

  // Get available states from the combined data
  const stateOptions = useMemo(() => {
    const values = allServices.flatMap(service =>
      getField(service, ['state', 'applicable_state', 'states'])
        .split(',')
        .map(value => value.trim())
        .filter(Boolean)
    );

    return [...new Set(values)].sort();
  }, [allServices]);

  // Get district options based on selected state
  const districtOptions = useMemo(() => {
    const values = allServices
      .filter(service => {
        if (!state) return true;

        const serviceState = getField(service, [
          'state',
          'applicable_state',
          'states'
        ]).toLowerCase();

        return serviceState.includes(state.toLowerCase());
      })
      .flatMap(service =>
        getField(service, [
          'district',
          'applicable_district',
          'districts'
        ])
          .split(',')
          .map(value => value.trim())
          .filter(Boolean)
      );

    return [...new Set(values)].sort();
  }, [allServices, state]);

  // Apply search and all existing filters
  const filteredServices = useMemo(() => {
    return allServices.filter(service => {
      const searchableText = [
        service.name,
        service.description,
        service.category,
        getField(service, ['eligibility'])
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase();

      const level = getField(service, [
        'government_level',
        'scheme_level',
        'level',
        'government'
      ]).toLowerCase();

      const beneficiaries = getField(service, [
        'beneficiary_group',
        'beneficiaries',
        'target_group',
        'target_beneficiaries'
      ]).toLowerCase();

      const serviceState = getField(service, [
        'state',
        'applicable_state',
        'states'
      ]).toLowerCase();

      const serviceDistrict = getField(service, [
        'district',
        'applicable_district',
        'districts'
      ]).toLowerCase();

      const matchesSearch =
        !search || searchableText.includes(search.toLowerCase());

      const matchesLevel =
        !governmentLevel ||
        level.includes(governmentLevel.toLowerCase());

      const matchesBeneficiary =
        !beneficiary ||
        beneficiaries.includes(beneficiary.toLowerCase());

      const matchesState =
        !state ||
        serviceState.includes(state.toLowerCase());

      const matchesDistrict =
        !district ||
        serviceDistrict.includes(district.toLowerCase());

      return (
        matchesSearch &&
        matchesCategory(service, category) &&
        matchesLevel &&
        matchesBeneficiary &&
        matchesState &&
        matchesDistrict
      );
    });
  }, [
    allServices,
    search,
    category,
    governmentLevel,
    beneficiary,
    state,
    district
  ]);

  // Clear all filters
  function clearFilters() {
    setSearch('');
    setCategory('');
    setGovernmentLevel('');
    setBeneficiary('');
    setState('');
    setDistrict('');
  }

  // Open the correct details page based on record type
  function viewDetails(record) {
    if (record.recordType === 'scheme') {
      navigate(`/schemes/${record.id}`);
    } else {
      navigate(`/services/${record.id}`);
    }
  }

  return (
  <div className="government-services">

    <Navbar />

    <header className="schemes-intro">

        <p className="schemes-eyebrow">
          EXPLORE GOVERNMENT SCHEMES & SERVICES
        </p>

        <h1>Find schemes and services that support you.</h1>

        <p>
          Discover government schemes and public services,
          check eligibility and find out how to access them.
        </p>
      </header>

      <div className="schemes-search">
        <span>⌕</span>

        <input
          type="text"
          placeholder="Search schemes and services by name, category or keyword..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
      </div>

      <div className="schemes-layout">

        <aside className="schemes-filter-panel">

          <div className="filter-heading">
            <h2>Filters</h2>

            <button type="button" onClick={clearFilters}>
              Clear all
            </button>
          </div>

          <div className="filter-group">
            <label htmlFor="category-filter">Category</label>

            <select
              id="category-filter"
              value={category}
              onChange={e => setCategory(e.target.value)}
            >
              <option value="">All Categories</option>

              {categories.map(item => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="level-filter">Government Level</label>

            <select
              id="level-filter"
              value={governmentLevel}
              onChange={e => setGovernmentLevel(e.target.value)}
            >
              <option value="">All Levels</option>
              <option value="central">Central Government</option>
              <option value="state">State Government</option>
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="beneficiary-filter">Beneficiary Group</label>

            <select
              id="beneficiary-filter"
              value={beneficiary}
              onChange={e => setBeneficiary(e.target.value)}
            >
              <option value="">All Beneficiaries</option>

              {beneficiaryGroups.map(item => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="state-filter">State</label>

            <select
              id="state-filter"
              value={state}
              onChange={e => {
                setState(e.target.value);
                setDistrict('');
              }}
            >
              <option value="">All India / All States</option>

              {stateOptions.map(item => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="district-filter">District</label>

            <select
              id="district-filter"
              value={district}
              onChange={e => setDistrict(e.target.value)}
              disabled={districtOptions.length === 0}
            >
              <option value="">All Districts</option>

              {districtOptions.map(item => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>

            {districtOptions.length === 0 && (
              <small>
                District options appear when district data is available.
              </small>
            )}
          </div>

        </aside>

        <main className="schemes-results">

          <div className="results-heading">
            <div>
              <h2>Available Schemes & Services</h2>

              <p>
                {loading
                  ? 'Loading schemes and services...'
                  : `${filteredServices.length} records found`}
              </p>
            </div>
          </div>

          {loading && (
            <div className="schemes-message">
              Loading schemes and services...
            </div>
          )}

          {error && (
            <div className="schemes-message schemes-error">
              <p>{error}</p>

              <button type="button" onClick={fetchServices}>
                Retry
              </button>
            </div>
          )}

          {!loading && !error && filteredServices.length === 0 && (
            <div className="schemes-message">
              <h3>No matching records found</h3>

              <p>
                No schemes or services match your current search or filters.
                Try changing your filters or clearing them.
              </p>

              <button type="button" onClick={clearFilters}>
                Clear Filters
              </button>
            </div>
          )}

          {!loading && !error && (
            <div className="schemes-grid">

              {filteredServices.map(service => (
                <article
                  className="scheme-card"
                  key={`${service.recordType}-${service.id}`}
                >

                  <div className="scheme-card-top">

                    <span className="scheme-category">
                      {service.category ||
                        (service.recordType === 'scheme'
                          ? 'Government Scheme'
                          : 'Government Service')}
                    </span>

                    {getField(service, [
                      'government_level',
                      'scheme_level',
                      'level',
                      'government'
                    ]) && (
                      <span className="scheme-level">
                        {getField(service, [
                          'government_level',
                          'scheme_level',
                          'level',
                          'government'
                        ])}
                      </span>
                    )}

                  </div>

                  <h3>{service.name}</h3>

                  <p>
                    {service.description ||
                      'Details will be available soon.'}
                  </p>

                  <button
                    type="button"
                    onClick={() => viewDetails(service)}
                  >
                    View Details →
                  </button>

                </article>
              ))}

            </div>
          )}

        </main>

      </div>
    </div>
  );
}

export default GovernmentServices;
