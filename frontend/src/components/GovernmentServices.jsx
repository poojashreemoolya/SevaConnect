import Navbar from './Navbar';
import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import './GovernmentServices.css';
import { getServices } from '../services/api';
import { getSchemes } from '../services/schemeAPI';
import GoBackButton from './GoBackButton';
import { useLanguage } from '../context/LanguageContext';

const categories = [
  { value: 'Education & Scholarships', key: 'educationScholarships' },
  { value: 'Women & Child Welfare', key: 'womenChildWelfare' },
  { value: 'Agriculture', key: 'agriculture' },
  { value: 'Pension & Senior Citizens', key: 'pensionSeniorCitizens' },
  { value: 'Housing', key: 'housing' },
  { value: 'Social Welfare', key: 'socialWelfare' },
  { value: 'Certificates', key: 'certificates' },
  { value: 'Farmer Welfare', key: 'farmerWelfare' },
  { value: 'Land Records', key: 'landRecords' },
  { value: 'Pensions', key: 'pensions' },
  { value: 'Ration Card', key: 'rationCard' },
  { value: 'Scholarships', key: 'scholarships' }
];

const beneficiaryGroups = [
  { value: 'Students', key: 'students' },
  { value: 'Women', key: 'women' },
  { value: 'Farmers', key: 'farmers' },
  { value: 'Senior Citizens', key: 'seniorCitizens' },
  { value: 'Persons with Disabilities', key: 'personsWithDisabilities' },
  { value: 'Children', key: 'children' },
  { value: 'General Public', key: 'generalPublic' }
];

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
  const { t } = useLanguage();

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
  const [error, setError] = useState(false);

  // Fetch services and schemes
  async function fetchServices() {
    setLoading(true);
    setError(false);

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

    } catch (err) {
      console.error('Error loading schemes and services:', err);
      setError(true);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchServices();
  }, []);

  // Get available states
  const stateOptions = useMemo(() => {
    const values = allServices.flatMap(service =>
      getField(service, ['state', 'applicable_state', 'states'])
        .split(',')
        .map(value => value.trim())
        .filter(Boolean)
    );

    return [...new Set(values)].sort();
  }, [allServices]);

  // Get district options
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

  // Apply search and filters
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
        !state || serviceState.includes(state.toLowerCase());

      const matchesDistrict =
        !district || serviceDistrict.includes(district.toLowerCase());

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

  // Clear filters
  function clearFilters() {
    setSearch('');
    setCategory('');
    setGovernmentLevel('');
    setBeneficiary('');
    setState('');
    setDistrict('');
  }

  // Open details page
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
          {t('governmentServicesEyebrow')}
        </p>

        <h1>{t('governmentServicesTitle')}</h1>

        <p>
          {t('governmentServicesDescription')}
        </p>

      </header>

      <div className="schemes-search">

        <span>⌕</span>

        <input
          type="text"
          placeholder={t('searchServicesPlaceholder')}
          value={search}
          onChange={e => setSearch(e.target.value)}
        />

      </div>

      <div className="schemes-layout">

        <aside className="schemes-filter-panel">

          <div className="filter-heading">

            <h2>{t('filters')}</h2>

            <button type="button" onClick={clearFilters}>
              {t('clearAll')}
            </button>

          </div>

          {/* Category Filter */}
          <div className="filter-group">

            <label htmlFor="category-filter">
              {t('category')}
            </label>

            <select
              id="category-filter"
              value={category}
              onChange={e => setCategory(e.target.value)}
            >

              <option value="">
                {t('allCategories')}
              </option>

              {categories.map(item => (
                <option key={item.value} value={item.value}>
                  {t(item.key)}
                </option>
              ))}

            </select>

          </div>

          {/* Government Level Filter */}
          <div className="filter-group">

            <label htmlFor="level-filter">
              {t('governmentLevel')}
            </label>

            <select
              id="level-filter"
              value={governmentLevel}
              onChange={e => setGovernmentLevel(e.target.value)}
            >

              <option value="">
                {t('allLevels')}
              </option>

              <option value="central">
                {t('centralGovernment')}
              </option>

              <option value="state">
                {t('stateGovernment')}
              </option>

            </select>

          </div>

          {/* Beneficiary Filter */}
          <div className="filter-group">

            <label htmlFor="beneficiary-filter">
              {t('beneficiaryGroup')}
            </label>

            <select
              id="beneficiary-filter"
              value={beneficiary}
              onChange={e => setBeneficiary(e.target.value)}
            >

              <option value="">
                {t('allBeneficiaries')}
              </option>

              {beneficiaryGroups.map(item => (
                <option key={item.value} value={item.value}>
                  {t(item.key)}
                </option>
              ))}

            </select>

          </div>

          {/* State Filter */}
          <div className="filter-group">

            <label htmlFor="state-filter">
              {t('state')}
            </label>

            <select
              id="state-filter"
              value={state}
              onChange={e => {
                setState(e.target.value);
                setDistrict('');
              }}
            >

              <option value="">
                {t('allStates')}
              </option>

              {stateOptions.map(item => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}

            </select>

          </div>

          {/* District Filter */}
          <div className="filter-group">

            <label htmlFor="district-filter">
              {t('district')}
            </label>

            <select
              id="district-filter"
              value={district}
              onChange={e => setDistrict(e.target.value)}
              disabled={districtOptions.length === 0}
            >

              <option value="">
                {t('allDistricts')}
              </option>

              {districtOptions.map(item => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}

            </select>

            {districtOptions.length === 0 && (
              <small>
                {t('districtUnavailable')}
              </small>
            )}

          </div>

        </aside>

        <main className="schemes-results">

          <div className="results-heading">

            <div>

              <h2>{t('availableSchemes')}</h2>

              <p>
                {loading
                  ? t('loadingServices')
                  : `${filteredServices.length} ${t('recordsFound')}`}
              </p>

            </div>

          </div>

          {/* Loading */}
          {loading && (
            <div className="schemes-message">
              {t('loadingServices')}
            </div>
          )}

          {/* Error */}
          {error && (
            <div className="schemes-message schemes-error">

              <p>{t('unableToLoad')}</p>

              <button type="button" onClick={fetchServices}>
                {t('retry')}
              </button>

            </div>
          )}

          {/* No Results */}
          {!loading && !error && filteredServices.length === 0 && (
            <div className="schemes-message">

              <h3>{t('noMatchingRecords')}</h3>

              <p>{t('noMatchingDescription')}</p>

              <button type="button" onClick={clearFilters}>
                {t('clearAll')}
              </button>

            </div>
          )}

          {/* Scheme and Service Cards */}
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
                          ? t('governmentScheme')
                          : t('governmentService'))}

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
                    {service.description || t('detailsSoon')}
                  </p>

                  <button
                    type="button"
                    onClick={() => viewDetails(service)}
                  >
                    {t('viewDetails')} →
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