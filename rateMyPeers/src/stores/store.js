import { ref, computed, watch } from 'vue'
import { defineStore } from 'pinia'
import { useRouter } from 'vue-router'

export const useStore = defineStore("store", () => {
  const router = useRouter()

  const savedUser = localStorage.getItem('user');

  const currUser = ref({
    _id: null,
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

  const profileData = ref(null)
  const showProfile = ref(false)

  const outReports = ref([])
  const inReports = ref([])

  const userReviews = ref([])

  const allReports = ref([])

  const notifMsg = ref("")
  const msgIsVisible = ref(false)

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
          errorState.value = 'Cant modify, account already exists'
        } else {
          errorState.value = 'Server Error'
        }
        return false
      }

    successMsg.value = "Account Modified Successfully!"
    setTimeout(() => { successMsg.value = '' }, 5000)
    return true

    } catch (error) {
      console.log(error)
      return false
    }
  }


  async function findUser(username) {

    errorState.value = ''
    successMsg.value = ''

    const host = 'http://100.74.0.42:8000/api'
    const url = `${host}/users?limit=10&skip=10&search=""&sortBy=field.asc}`

    try {
      const response = await fetch(url, { 
          headers: getAuth() 
      })
      const data = await response.json()

      const userArray = data.users || []
    
      const found = userArray.find(u => u.username.toLowerCase() === username.toLowerCase())

      if (found) {
        return found._id
      } else {
        errorState.value = 'User not found'
        return null;
      }
    } catch (error) {
      console.error("SEARCH CRASHED:", error)
      return null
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
        profileData.value = result
        showProfile.value = true
      } else {
        errorState.value = 'Could not fetch profile'
      }
    } catch (err) {
      errorState.value = 'Server connection failed'
    }
  }  
  

  async function getReviews() {

    const host = 'http://100.74.0.42:8000/api'
    const url = host + "/reviews?limit=10&skip=10&revieweeId=#&sortBy=field:asc"

    try {
      const response = await fetch(url, {
        method: 'GET',
        headers: getAuth(),
      })
      const data = await response.json()
      userReviews.value = data.userReviews || []
    } catch (e) {
      console.error("Failed to fetch reviews", e)
    }
  }


  async function sendReview(review) {
    const host = 'http://100.74.0.42:8000/api'
    const url = "/review"

    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: getAuth(),
      })
      if (response.ok) {
        alert("Review sent!")
      } else {
        alert("Could not send review")
      }
    } catch (e) {
        console.error("Review Error:", e)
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


  async function sendReport(report) {
    const host = 'http://100.74.0.42:8000/api'
    const url = host + "/review/:review_id/reports"

    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: getAuth(),
      })
      if (response.ok) {
        alert("Report sent!")
      } else {
        alert("Could not send report")
      }
    } catch (e) {
        console.error("Report Error:", e)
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




  return { currUser, capitalUser, targetUser, errorState, successMsg, isAuth, profileData, 
    showProfile, outReports, inReports, userReviews, allReports, notifMsg, msgIsVisible, 
    getAuth, getProfile, signIn, createAcc, modifyAcc, verifyEmail, signOut, 
    findUser, getReviews, sendReview, getReports, denyReport, confReport, sendReport,
    showSuccess 
  }


})