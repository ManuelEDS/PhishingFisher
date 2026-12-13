function getCookie(name) {
  const cookies = document.cookie ? document.cookie.split(';') : []
  for (const raw of cookies) {
    const cookie = raw.trim()
    if (cookie.startsWith(`${name}=`)) {
      return decodeURIComponent(cookie.slice(name.length + 1))
    }
  }
  return ''
}

export async function ensureCsrfCookie() {
  if (!getCookie('csrftoken')) {
    await fetch('/api/auth/csrf/', {
      method: 'GET',
      credentials: 'include',
    })
  }
}

async function request(url, options = {}) {
  const method = (options.method || 'GET').toUpperCase()
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  }

  if (method !== 'GET' && method !== 'HEAD') {
    await ensureCsrfCookie()
    const csrfToken = getCookie('csrftoken')
    if (csrfToken) {
      headers['X-CSRFToken'] = csrfToken
    }
  }

  const response = await fetch(url, {
    ...options,
    method,
    headers,
    credentials: 'include',
  })

  let data = null
  try {
    data = await response.json()
  } catch {
    data = null
  }

  if (!response.ok) {
    const errorMessage = extractErrorMessage(data) || `Error ${response.status}`
    const err = new Error(errorMessage)
    err.status = response.status
    err.data = data
    throw err
  }

  return data
}

function extractErrorMessage(data) {
  if (!data) return ''
  if (typeof data.detail === 'string') return data.detail
  if (typeof data.message === 'string') return data.message
  if (Array.isArray(data.non_field_errors) && data.non_field_errors.length > 0) {
    return data.non_field_errors[0]
  }
  if (typeof data === 'object') {
    for (const [key, value] of Object.entries(data)) {
      if (Array.isArray(value) && value.length > 0) {
        return `${key}: ${value[0]}`
      }
      if (typeof value === 'string') {
        return value
      }
    }
  }
  return ''
}

export const api = {
  getProfile: () => request('/api/auth/me/'),
  register: (payload) =>
    request('/api/auth/register/', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  login: (payload) =>
    request('/api/auth/login/', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  logout: () =>
    request('/api/auth/logout/', {
      method: 'POST',
    }),
  regenerateApiKey: () =>
    request('/api/auth/regenerate-api-key/', {
      method: 'POST',
    }),
  analyzeEmail: (payload) =>
    request('/api/analyze/', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
}
