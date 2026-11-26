
import Navbar from './Navbar';
import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import './GovernmentServices.css';
import { getStagingSchemes } from '../services/schemeAPI';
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
  { value: 'Scholarships', key: 'scholarships' },
  { value: 'Health', key: 'health' },
  { value: 'Disability & Accessibility' },
  { value: 'Other' }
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
      if (Array.isArray(value)) return value.join(' ');
      if (typeof value === 'object') return JSON.stringify(value);
      return String(value);
    }
  }

  return '';
}

function formatCategory(category) {
  const categoryMap = {
    education: 'Education & Scholarships',
    women_child: 'Women & Child Welfare',
    agriculture: 'Agriculture',
    pension: 'Pension & Senior Citizens',
    housing: 'Housing',
    health: 'Health',
    disability: 'Disability & Accessibility',
    other: 'Other'
  };

  return categoryMap[category] || 'Other';
}

function inferGovernmentLevel(authority) {
  const value = (authority || '').toLowerCase();

  if (
    value.includes('government of india') ||
    value.includes('central government') ||
    value.startsWith('ministry of')
  ) {
    return 'central';
  }

  if (
    value.includes('state government') ||
    value.includes('government of karnataka') ||
    value.includes('government of tamil nadu') ||
    value.includes('government of kerala') ||
    value.includes('government of maharashtra') ||
    value.includes('government of telangana') ||
    value.includes('government of andhra pradesh')
  ) {
    return 'state';
  }

  return '';
}

function inferBeneficiaries(eligibility) {
  const text = typeof eligibility === 'string'
    ? eligibility.toLowerCase()
    : JSON.stringify(eligibility || {}).toLowerCase();

  const groups = [];

  if (/student|school|college|education|scholarship/.test(text)) {
    groups.push('Students');
  }

  if (/women|woman|female|girl|mother/.test(text)) {
    groups.push('Women');
  }

  if (/farmer|agricultur|cultivat/.test(text)) {
    groups.push('Farmers');
  }

  if (/senior citizen|elderly|old age/.test(text)) {
    groups.push('Senior Citizens');
  }

  if (/disabilit|divyang|differently abled/.test(text)) {
    groups.push('Persons with Disabilities');
  }

  if (/child|children|minor|girl child/.test(text)) {
    groups.push('Children');
  }

  return groups.length ? groups : ['General Public'];
}

function matchesCategory(service, selectedCategory) {
  if (!selectedCategory) return true;

  const value = (service.category || '').toLowerCase();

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
    Scholarships: ['scholarship'],
    Health: ['health'],
    'Disability & Accessibility': ['disability'],
    Other: ['other']
  };

  return (categoryKeywords[selectedCategory] || [
    selectedCategory.toLowerCase()
  ]).some(keyword => value.includes(keyword));
}

function normalizeImportedScheme(scheme) {
  const jurisdictions = Array.isArray(scheme.jurisdictions)
    ? scheme.jurisdictions
    : [];

  const authority = scheme.issuing_authority || '';

  return {
    ...scheme,
    name: scheme.scheme_name,
    category: formatCategory(scheme.scheme_category),
    description: scheme.benefit_summary || '',
    eligibility: scheme.eligibility || {},
    state: jurisdictions.filter(item => item !== 'All').join(', '),
    jurisdictions,
    government_level: inferGovernmentLevel(authority),
    beneficiary_group: inferBeneficiaries(scheme.eligibility),
    district: '',
    recordType: 'imported'
  };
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
  const [error, setError] = useState('');

  async function fetchServices() {
    setLoading(true);
    setError('');

    try {
      const result = await getStagingSchemes({
        page: 1,
        limit: 3000
      });

      const importedRecords = Array.isArray(result.data)
        ? result.data.map(normalizeImportedScheme)
        : [];

      setAllServices(importedRecords);

      console.log('Imported schemes received:', importedRecords.length);
      console.log(
        'Imported categories:',
        [...new Set(importedRecords.map(item => item.category))]
      );
    } catch (err) {
      console.error('Error loading imported schemes:', err);

      setError('unableToLoad');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchServices();
  }, []);

  // Get available states from imported scheme jurisdictions.
  const stateOptions = useMemo(() => {
    const values = allServices.flatMap(service =>
      service.jurisdictions.filter(item => item !== 'All')
    );

    return [...new Set(values)].sort();
  }, [allServices]);

  // District data is not currently available in imported records.
  const districtOptions = useMemo(() => [], []);

  // Apply search and filters.
  const filteredServices = useMemo(() => {
    return allServices.filter(service => {
      const searchableText = [
        service.name,
        service.description,
        service.category,
        service.issuing_authority,
        getField(service, ['eligibility']),
        getField(service, ['jurisdictions']),
        getField(service, ['documents'])
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase();

      const matchesSearch =
        !search || searchableText.includes(search.toLowerCase());

      const matchesLevel =
        !governmentLevel ||
        service.government_level === governmentLevel.toLowerCase();

      const beneficiaries = Array.isArray(service.beneficiary_group)
        ? service.beneficiary_group.join(' ').toLowerCase()
        : '';

      const matchesBeneficiary =
        !beneficiary ||
        beneficiaries.includes(beneficiary.toLowerCase());

      const matchesState =
        !state ||
        service.jurisdictions.includes(state) ||
        service.jurisdictions.includes('All');

      const matchesDistrict =
        !district ||
        getField(service, ['districts'])
          .toLowerCase()
          .includes(district.toLowerCase());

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

  function clearFilters() {
    setSearch('');
    setCategory('');
    setGovernmentLevel('');
    setBeneficiary('');
    setState('');
    setDistrict('');
  }

  function viewDetails(record) {
    navigate(`/staging-schemes/${record.id}`);
  }

  return (
    <div className="government-services">
      <Navbar />

      <header className="schemes-intro">
        <p className="schemes-eyebrow">
          {t('governmentServicesEyebrow')}
        </p>

        <h1>{t('governmentServicesTitle')}</h1>

        <p>{t('governmentServicesDescription')}</p>
      </header>

      <div className="schemes-search">
        <span aria-hidden="true">⌕</span>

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

          <div className="filter-group">
            <label htmlFor="category-filter">{t('category')}</label>

            <select
              id="category-filter"
              value={category}
              onChange={e => setCategory(e.target.value)}
            >
              <option value="">{t('allCategories')}</option>

              {categories.map(item => (
                <option key={item.value} value={item.value}>
                  {item.key ? t(item.key) : item.value}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="level-filter">{t('governmentLevel')}</label>

            <select
              id="level-filter"
              value={governmentLevel}
              onChange={e => setGovernmentLevel(e.target.value)}
            >
              <option value="">{t('allLevels')}</option>
              <option value="central">{t('centralGovernment')}</option>
              <option value="state">{t('stateGovernment')}</option>
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="beneficiary-filter">
              {t('beneficiaryGroup')}
            </label>

            <select
              id="beneficiary-filter"
              value={beneficiary}
              onChange={e => setBeneficiary(e.target.value)}
            >
              <option value="">{t('allBeneficiaries')}</option>

              {beneficiaryGroups.map(item => (
                <option key={item.value} value={item.value}>
                  {t(item.key)}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="state-filter">{t('state')}</label>

            <select
              id="state-filter"
              value={state}
              onChange={e => {
                setState(e.target.value);
                setDistrict('');
              }}
            >
              <option value="">{t('allStates')}</option>

              {stateOptions.map(item => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="district-filter">{t('district')}</label>

            <select
              id="district-filter"
              value={district}
              onChange={e => setDistrict(e.target.value)}
              disabled={districtOptions.length === 0}
            >
              <option value="">{t('allDistricts')}</option>

              {districtOptions.map(item => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>

            {districtOptions.length === 0 && (
              <small>{t('districtUnavailable')}</small>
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

          {loading && (
            <div className="schemes-message">
              {t('loadingServices')}
            </div>
          )}

          {!loading && error && (
            <div className="schemes-message schemes-error">
              <p>{t(error)}</p>

              <button type="button" onClick={fetchServices}>
                {t('retry')}
              </button>
            </div>
          )}

          {!loading && !error && filteredServices.length === 0 && (
            <div className="schemes-message">
              <h3>{t('noMatchingRecords')}</h3>

              <p>{t('noMatchingDescription')}</p>

              <button type="button" onClick={clearFilters}>
                {t('clearAll')}
              </button>
            </div>
          )}

          {!loading && !error && filteredServices.length > 0 && (
            <div className="schemes-grid">
              {filteredServices.map(service => (
                <article
                  className="scheme-card"
                  key={`imported-${service.id}`}
                >
                  <div className="scheme-card-top">
                    <span className="scheme-category">
                      {service.category}
                    </span>

                    <span className="scheme-level">
                      Under review
                    </span>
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
