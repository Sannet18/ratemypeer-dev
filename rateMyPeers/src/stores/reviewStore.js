import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getAuth } from '../../util/auth'

export const useReviewStore = defineStore('reviewStore', () => {
  const userReviews = ref([])
  const allowedKeywords = ref([])

  const URL = 'http://100.74.0.42:8000/api'

  async function getReviews(revieweeId) {
    if (!revieweeId) return

    const url = `${URL}/reviews?limit=100&skip=0&revieweeId=${revieweeId}&sortBy=createdAt:desc`

    try {
      const response = await fetch(url, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      })
      const data = await response.json()

      userReviews.value = Array.isArray(data) ? data : []
    } catch (e) {
      console.error('Failed to fetch reviews', e)
    }
  }

  async function sendReview(review) {
    const options = {
      method: 'POST',
      headers: getAuth(),
      body: JSON.stringify(review),
    }

    console.log(`POST /review with body`, review)

    try {
      const response = await fetch(`${URL}/review`, options)
      console.log(`Response status: ${response.status}`)

      if (response.ok) {
        alert('Review sent!')
        return true
      } else {
        alert('Could not send review')
        const result = await response.json()
        console.log(result)
        return false
      }
    } catch (e) {
      console.error('Review Error:', e)
      return false
    }
  }

  async function getKeywords() {
    try {
      const response = await fetch(`${URL}/keywords`)

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`)
      }

      const data = await response.json()

      allowedKeywords.value = Array.isArray(data.keywords) ? data.keywords : []

      return true
    } catch (error) {
      console.error('Failed to fetch keywords:', error)
      return false
    }
  }

  return {
    userReviews,
    allowedKeywords,
    getKeywords,
    getReviews,
    sendReview,
  }
})
