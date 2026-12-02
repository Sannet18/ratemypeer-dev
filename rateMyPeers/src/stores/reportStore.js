import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getAuth } from '../../util/auth'

// Turns any error body the Django backend sends into one readable message
// ({ detail: "..." } from the moderation views)
function readError(result, fallback) {
  if (!result) return fallback
  if (typeof result === 'string') return result
  if (result.detail) return result.detail
  const messages = Object.values(result)
    .flat()
    .filter((m) => typeof m === 'string')
  return messages.length ? messages.join(' ') : fallback
}

export const useReportStore = defineStore('reportStore', () => {
  const reports = ref([]) // list on the moderation page
  const selectedReport = ref(null) // full details of the report being looked at
  const appeals = ref([]) // appeals list on the moderation page
  const users = ref([]) // users list on the moderation page (Users tab)
  const usersCount = ref(0) // total matching users (the list shows up to 50)

  const isLoading = ref(false)
  const errorState = ref('')

  const URL = 'http://100.74.0.42:8000/api'

  // small helper so every request handles errors the same way
  // returns the JSON body on success, or null on failure (errorState is set)
  async function request(path, { method = 'GET', body, fallback = 'Something went wrong.' } = {}) {
    errorState.value = ''
    try {
      const response = await fetch(`${URL}${path}`, {
        method,
        headers: getAuth(),
        body: body ? JSON.stringify(body) : undefined,
      })
      const result = await response.json().catch(() => null)

      if (!response.ok) {
        if (response.status === 401) errorState.value = 'Please sign in again.'
        else errorState.value = readError(result, fallback)
        return null
      }
      return result ?? {}
    } catch (e) {
      errorState.value = 'Unable to connect to the server.'
      return null
    }
  }

  // swap an updated report into the list (after confirm/deny)
  function replaceReport(updated) {
    reports.value = reports.value.map((r) => (r.id === updated.id ? { ...r, ...updated } : r))
    if (selectedReport.value?.id === updated.id) {
      selectedReport.value = { ...selectedReport.value, ...updated }
    }
  }

  // report a review
  async function sendReport(reviewId, report) {
    const result = await request(`/review/${reviewId}/reports`, {
      method: 'POST',
      body: { reason: report.reason },
      fallback: 'Could not send report.',
    })
    return result !== null
  }

  // report a user's account
  async function reportUser(userId, reason) {
    const result = await request(`/users/${userId}/reports`, {
      method: 'POST',
      body: { reason },
      fallback: 'Could not send report.',
    })
    return result !== null
  }

  // For the mod only
  async function getReports({ status = 'pending', type = '', limit = 50, skip = 0 } = {}) {
    isLoading.value = true

    const params = new URLSearchParams({ limit, skip })
    if (status) params.set('status', status) // leave out = all statuses
    if (type) params.set('type', type) // leave out = both types

    const result = await request(`/reports?${params}`, { fallback: 'Could not load reports.' })
    isLoading.value = false

    reports.value = Array.isArray(result) ? result : []
    return result !== null
  }

  async function getReportDetails(reportId) {
    selectedReport.value = null
    const result = await request(`/reports/${reportId}`, { fallback: 'Could not load report.' })
    if (result) selectedReport.value = result
    return result
  }

  // confirming a review report also removes (soft-deletes) that review
  async function confirmReport(reportId, reasoning) {
    const result = await request(`/reports/${reportId}/confirm`, {
      method: 'POST',
      body: { reasoning },
      fallback: 'Could not confirm report.',
    })
    if (result) replaceReport(result)
    return result !== null
  }

  async function denyReport(reportId, reasoning) {
    const result = await request(`/reports/${reportId}/deny`, {
      method: 'POST',
      body: { reasoning },
      fallback: 'Could not deny report.',
    })
    if (result) replaceReport(result)
    return result !== null
  }

  // each user: id, firstName, lastName, username, email, role, status, banReason, confirmedViolations
  // (this endpoint is new: see moderation_users in moderation/views.py)
  async function getUsers({ status = 'all', search = '' } = {}) {
    isLoading.value = true

    const params = new URLSearchParams({ status, limit: 50, skip: 0 })
    if (search.trim()) params.set('search', search.trim())

    const result = await request(`/moderation/users?${params}`, {
      fallback: 'Could not load users.',
    })
    isLoading.value = false

    users.value = result?.results || []
    usersCount.value = result?.count || 0
    return result !== null
  }

  // update one user in the Users list after a ban/unban
  function updateUser(updated) {
    users.value = users.value.map((u) => (u.id === updated.id ? { ...u, ...updated } : u))
  }

  // (moderators can't be banned, and the server logs the user out)
  async function banUser(userId, reason) {
    const result = await request(`/users/${userId}/ban`, {
      method: 'POST',
      body: { reason },
      fallback: 'Could not ban user.',
    })
    if (result) updateUser(result)
    return result
  }

  async function unbanUser(userId) {
    const result = await request(`/users/${userId}/unban`, {
      method: 'POST',
      fallback: 'Could not unban user.',
    })
    if (result) updateUser(result)
    return result
  }

  async function getAppeals(status = 'pending') {
    isLoading.value = true

    const params = new URLSearchParams({ limit: 50, offset: 0 })
    if (status) params.set('status', status)

    const result = await request(`/appeals?${params}`, { fallback: 'Could not load appeals.' })
    isLoading.value = false

    appeals.value = result?.results || []
    return result !== null
  }

  async function decideAppeal(appealId, decision, reasoning) {
    const result = await request(`/appeals/${appealId}/${decision}`, {
      method: 'POST',
      body: { reasoning },
      fallback: 'Could not save the decision.',
    })
    if (result) {
      appeals.value = appeals.value.map((a) => (a.id === result.id ? result : a))
    }
    return result !== null
  }

  return {
    reports,
    selectedReport,
    appeals,
    users,
    usersCount,
    isLoading,
    errorState,
    sendReport,
    reportUser,
    getReports,
    getReportDetails,
    confirmReport,
    denyReport,
    getUsers,
    banUser,
    unbanUser,
    getAppeals,
    decideAppeal,
  }
})
