import { ref, computed, watch } from 'vue'
import { defineStore } from 'pinia'
import { useRouter } from 'vue-router'

export const useStore = defineStore("store", () => {
  const router = useRouter()

  const savedUser = localStorage.getItem('user');

  const currUser = ref({
    id: null,
    username: null
  })

  if (savedUser && savedUser !== '[object Object]') {
    try {
      const parsed = JSON.parse(savedUser)
      currUser.value = parsed;
    } catch (e) {
      console.error("Storage parse error", e);
    }
  }

  const getAuth = () => ({
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${authToken.value}`
  })

  const authToken = ref(localStorage.getItem('authToken') || null)
  const targetUser = ref(null)

  const errorState = ref('')
  const successMsg = ref('')

  const outReports = ref([])
  const inReports = ref([])

  const userReviews = ref([])

  const allReports = ref([])

  const notifMsg = ref("")
  const msgIsVisible = ref(false)

  const selectedStudent = ref(null)
  const searchResults = ref([])

  const capitalUser = computed(() => {
    if (!currUser.value) return ''
    const name = currUser.value.username
    return name.charAt(0).toUpperCase() + name.slice(1)
  })

  const isAuth = computed(() => {
    return !!currUser.value.username
  })

  async function createAcc(user) {

    errorState.value = ''
    successMsg.value = ''
        
    const host = 'http://100.74.0.42:8000/api'
    /*const host = 'http://localhost:4500'*/
    const url = host + '/user'

    const options = {
      method: 'POST',
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(user),
    }

    console.log(`POST /user with body`, user)

    try {
      const response = await fetch(url, options)
      console.log(`Response status: ${response.status}`)

      if (!response.ok) {
        const result = await response.json()
        console.log(result)

        if (response.status === 400) {
          console.log(result)
          let errMessage = 'Validation Error'
          if (result.errors) {
            errMessage += ' ' + Object.values(result.errors).map(err => err.message).join(' ')
          }
          errorState.value = errMessage;
        } else if (response.status === 409) {
          errorState.value = 'Duplicate account'
        } else {
          errorState.value = 'Server Error'
        }
        return false
      }

    successMsg.value = "Account Created Successfully!"
    setTimeout(() => { successMsg.value = '' }, 5000)
    return true

    } catch (error) {
      console.log(error)
      return false
    }
  }


  async function signIn(user) {

    errorState.value = ''
    successMsg.value = ''

    const host = 'http://100.74.0.42:8000/api'
    const url = host + '/user/login'

    const options = {
      method: 'POST',
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(user),
    }

    console.log(`POST /user/login for: `, user)

    try {
      const response = await fetch(url, options)
      console.log(`Response status: ${response.status}`)

      if (!response.ok) {
        if (response.status === 401 || response.status === 400) {
          errorState.value = 'Invalid email address or password'
        } else {
          errorState.value = 'Server error'
        }
        return false
      }

      const result = await response.json()
      if (response.ok) {
        currUser.value = result.user
        authToken.value = result.authToken

        localStorage.setItem('user', JSON.stringify(result.user))
        localStorage.setItem('authToken', result.authToken)
      }

      return true

      } catch (error) {
        console.log(error)
        return false
      }
    }


 async function verifyEmail(code) {
    errorState.value = ''
    successMsg.value = ''
        
    const host = 'http://100.74.0.42:8000/api'
    const url = host + '/verify-email'

    const options = {
      method: 'POST',
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(code),
    }

    console.log(`POST /verify-email with body`, code)

    try {
      const response = await fetch(url, options)
      console.log(`Response status: ${response.status}`)

      if (!response.ok) {
        const result = await response.json()
        console.log(result)

        if (response.status === 400) {
          let errMessage = 'Validation Error'
          if (result.errors) {
            errMessage += ' ' + Object.values(result.errors).map(err => err.message).join(' ')
          }
          errorState.value = errMessage;
        } else if (response.status === 409) {
          errorState.value = ''
        } else {
          errorState.value = 'Server Error'
        }
        return false
      }

      successMsg.value = "Account Created Successfully!"
      setTimeout(() => { successMsg.value = '' }, 5000)
      return true

    } catch (error) {
      console.log(error)
      return false
    }
  }
    

  function signOut() {
    currUser.value = { username: null }
    localStorage.removeItem('username')
    localStorage.removeItem('authToken')
  }


  async function modifyAcc(user) {

    errorState.value = ''
    successMsg.value = ''
        
    const host = 'http://100.74.0.42:8000/api'
    const url = host + '/user'

    const options = {
      method: 'PATCH',
      headers: getAuth(),
      body: JSON.stringify(user),
    }

    console.log(`PATCH /user with body`, user)

    try {
      const response = await fetch(url, options)
      const result = await response.json()
      console.log(`Response status: ${response.status}`)

      if (!response.ok) {
        console.log(result)

        if (response.status === 400) {
          let errMessage = 'Validation Error'
          if (result.errors) {
            errMessage += ' ' + Object.values(result.errors).map(err => err.message).join(' ')
          }
          errorState.value = errMessage;
        } else if (response.status === 403) {
          errorState.value = 'Incorrect Password'
        } else if (response.status === 409 || response.status === 410) {
          errorState.value = 'Cant modify, account already exists'
        } else {
          errorState.value = 'Server Error'
        }
        return false
      }

      currUser.value = result
    
      successMsg.value = "Account Modified Successfully!"
      setTimeout(() => { successMsg.value = '' }, 5000)
      return true

    } catch (error) {
      console.log(error)
      return false
    }
  }

  async function findUser(search) {

    if (!search.trim()) {
      searchResults.value = []
      return
    }

    errorState.value = ''
    successMsg.value = ''

    const host = 'http://100.74.0.42:8000/api'
    const url = `${host}/users?limit=10&skip=0&search=${encodeURIComponent(search)}&sortBy=firstName:asc`

    const options = {
      method: 'GET',
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(username),
    }

    try {
      const response = await fetch(url, options)
      const userArray = await response.json()

      searchResults.value = userArray.filter(u => u.firstName.toLowerCase().startsWith(search.trim().toLowerCase()))
    
    } catch (error) {
      console.error("SEARCH CRASHED:", error)
      searchResults.value = []
    }
  }

    async function getProfile() {
  
    const host = 'http://100.74.0.42:8000/api'
    const url = host + '/user'

    try {
      const response = await fetch(url, {
        method: 'GET',
        headers: getAuth(),
      })

      if (response.ok) {
        const result = await response.json()
        currUser.value = result
        return result
      } else {
        errorState.value = 'Could not fetch profile'
        return null
      }
    } catch (err) {
      errorState.value = 'Server connection failed'
      return null
    }
  } 
  
  
  async function setPfp(file) {
    errorState.value = ''
    successMsg.value = ''

    const host = 'http://100.74.0.42:8000/api'
    const url = host + '/profile-photo'
    
    const uploadData = new FormData()
    uploadData.append('photo', file)

    const headers = getAuth()
    delete headers['Content-Type']

    try {
      const response = await fetch(url, {
        method: 'PATCH',
        headers,
        body: uploadData,
      })

      const result = await response.json()

      if (!response.ok) {
        if (response.status === 413) {
          errorState.value = "Image is too large (max 5 MB)"
        } else if (response.status === 400) {
          errorState.value = result.message || 'Invalid file format (use png, jpg, or webp)'
        } else {
          errorState.value = 'Failed to upload profile photo'
        }
          return false
      }

      currUser.value = result
      successMsg.value = "Profile photo updated"
      setTimeout(() => { successMsg.value = '' }, 5000)
      return true
    } catch (err) {
      return false
    }

  }
  
  async function getReviews(revieweeId) {
    if (!revieweeId) return

    const host = 'http://100.74.0.42:8000/api'
    const url = `${host}/reviews?limit=10&skip=0&revieweeId=${revieweeId}&sortBy=createdAt:desc`

    try {
      const response = await fetch(url, {
        method: 'GET',
        headers: {
          "Content-Type": "application/json"
        },
      })
      const data = await response.json()

      userReviews.value = Array.isArray(data) ? data : []
    } catch (e) {
      console.error("Failed to fetch reviews", e)
    }
  }


  async function sendReview(review) {
    const host = 'http://100.74.0.42:8000/api'
    const url = host + "/review"

    const options = {
      method: 'POST',
      headers: getAuth(),
      body: JSON.stringify(review),
    }

    console.log(`POST /review with body`, review)

    try {
      const response = await fetch(url, options)
      console.log(`Response status: ${response.status}`)

      if (response.ok) {
        alert("Review sent!")
        return true
      } else {
        alert("Could not send review")
        const result = await response.json()
        console.log(result)
        return false
      }
    } catch (e) {
        console.error("Review Error:", e)
        return false
    }
  }

  async function getReports() {

    const host = 'http://100.74.0.42:8000/api'
    const url = host + "/reports?status=pending&type=review|account&limit=10&skip=10"

    try {
      const response = await fetch(url, {
        method: 'GET',
        headers: getAuth(),
      })
      const data = await response.json()
      allReports.value = data.reports || []
    } catch (e) {
      console.error("Failed to fetch reports", e)
    }
  }


  async function denyReport() {
    const host = 'http://100.74.0.42:8000/api'
    const url = host + "/reports/:report_id/deny"

     try {
      const response = await fetch(url, {
        method: 'POST',
        headers: getAuth(),
      })
    } catch (e) {}
  }


  async function confReport() {
    const host = 'http://100.74.0.42:8000/api'
    const url = host + "/reports/:report_id/confirm"

     try {
      const response = await fetch(url, {
        method: 'POST',
        headers: getAuth(),
      })
    } catch (e) {}
  }


  async function sendReport(reviewId, report) {
    const host = 'http://100.74.0.42:8000/api'
    const url = `${host}/review/${reviewId}/reports`

    const options = {
      method: 'POST',
      headers: getAuth(),
      body: JSON.stringify(report),
    }

    console.log(`POST /review with body`, report)

    try {
      const response = await fetch(url, options)
      console.log(`Response status: ${response.status}`)

      if (response.ok) {
        alert("Report sent!")
        return true
      } else {
        alert("Could not send report")
        const result = await response.json()
        console.log(result)
        return false
      }
    } catch (e) {
        console.error("Review Error:", e)
        return false
    }
  }


  async function showSuccess(msg = "", duration = 3000) {
    notifMsg.value = msg
    msgIsVisible.value = true

    setTimeout(() => {
      notifMsg.value = ""
      msgIsVisible.value = false
    }, duration)
  }




  return { currUser, capitalUser, targetUser, errorState, successMsg, isAuth, 
    outReports, inReports, userReviews, allReports, notifMsg, msgIsVisible, selectedStudent, 
    searchResults, getAuth, getProfile, setPfp, signIn, createAcc, modifyAcc, verifyEmail, signOut, 
    findUser, getProfile, getReviews, sendReview, getReports, denyReport, confReport, sendReport,
    showSuccess 
  }


})