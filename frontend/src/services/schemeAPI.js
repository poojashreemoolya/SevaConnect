
const API_BASE_URL = '/api';

async function fetchSchemeData(endpoint) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`);
  const result = await response.json();

  if (!response.ok || !result.success) {
    throw new Error(result.message || 'Unable to load scheme information.');
  }

  return result.data;
}

// Existing SevaConnect schemes
export function getSchemes(filters = {}) {
  const params = new URLSearchParams();

  if (filters.search) {
    params.append('search', filters.search);
  }

  if (filters.state) {
    params.append('state', filters.state);
  }

  if (filters.verification_status) {
    params.append('verification_status', filters.verification_status);
  }

  const query = params.toString();

  return fetchSchemeData(`/schemes${query ? `?${query}` : ''}`);
}

export function getSchemeById(id) {
  return fetchSchemeData(`/schemes/${id}`);
}

// Imported staging schemes
export async function getStagingSchemes(filters = {}) {
  const params = new URLSearchParams();

  if (filters.search) params.append('search', filters.search);
  if (filters.category) params.append('category', filters.category);
  if (filters.state) params.append('state', filters.state);

  if (filters.jurisdiction) {
    params.append('jurisdiction', filters.jurisdiction);
  }

  params.append('page', filters.page || 1);
  params.append('limit', filters.limit || 24);

  const response = await fetch(
    `${API_BASE_URL}/staging-schemes?${params.toString()}`
  );

  const result = await response.json();

  if (!response.ok || !result.success) {
    throw new Error(result.message || 'Unable to load imported schemes.');
  }

  // Return the complete response for pagination.
  return result;
}

// Individual imported scheme details
export function getStagingSchemeById(id) {
  return fetchSchemeData(`/staging-schemes/${id}`);
}
