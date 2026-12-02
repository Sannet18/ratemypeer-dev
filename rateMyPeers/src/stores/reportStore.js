import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getAuth } from '../../util/auth'

export const useReportStore = defineStore('reportStore', () => {
  const outReports = ref([])
  const inReports = ref([])
  const allReports = ref([])

  const URL = 'http://100.74.0.42:8000/api'

  async function getReports() {
    const url = `${URL}/reports?status=pending&type=review|account&limit=10&skip=10`

    try {
      const response = await fetch(url, {
        method: 'GET',
        headers: getAuth(),
      })
      const data = await response.json()
      allReports.value = data.reports || []
    } catch (e) {
      console.error('Failed to fetch reports', e)
    }
  }

  // TODO: replace :report_id with the real report id
  async function denyReport() {
    try {
      await fetch(`${URL}/reports/:report_id/deny`, {
        method: 'POST',
        headers: getAuth(),
      })
    } catch (e) {}
  }

  // TODO: replace :report_id with the real report id
  async function confReport() {
    try {
      await fetch(`${URL}/reports/:report_id/confirm`, {
        method: 'POST',
        headers: getAuth(),
      })
    } catch (e) {}
  }

  async function sendReport(reviewId, report) {
    const options = {
      method: 'POST',
      headers: getAuth(),
      body: JSON.stringify(report),
    }

    console.log(`POST /review/${reviewId}/reports with body`, report)

    try {
      const response = await fetch(`${URL}/review/${reviewId}/reports`, options)
      console.log(`Response status: ${response.status}`)

      if (response.ok) {
        alert('Report sent!')
        return true
      } else {
        alert('Could not send report')
        const result = await response.json()
        console.log(result)
        return false
      }
    } catch (e) {
      console.error('Report Error:', e)
      return false
    }
  }

  return {
    outReports,
    inReports,
    allReports,
    getReports,
    denyReport,
    confReport,
    sendReport,
  }
})
