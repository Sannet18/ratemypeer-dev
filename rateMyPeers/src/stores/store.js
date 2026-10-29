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
        
    const host = '' /*fill this line*/
    const url = host + '/signup'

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


  async function signIn(username, password) {

    errorState.value = ''
    successMsg.value = ''

    const host = '' /*fill this in*/
    const url = host + '/signin'

    const options = {
      method: 'POST',
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ username, password }),
    }

    console.log(`POST /signin for: ${username}`)

    try {
      const response = await fetch(url, options)
      console.log(`Response status: ${response.status}`)

       if (!response.ok) {
        if (response.status === 401 || response.status === 400) {
          errorState.value = 'Invalid username or password'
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

  function generateEmailCode() {

  }

  function verifyEmail(code) {

  }
    

  function signOut() {
    currUser.value = { username: null }
    localStorage.removeItem('username')
    localStorage.removeItem('authToken')
  }


  const getAuth = () => ({
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${authToken.value}`
  })


  async function modifyAcc(user) {

    errorState.value = ''
    successMsg.value = ''
        
    const host = '' /*fill this line*/
    const url = host + '/account'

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

    const host = '' /*fill this line*/
    const url = `${host}/users?limit=10&search=${encodeURIComponent(username)}`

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
  
    const host = '' /*fill this line*/
    const url = host + '/account'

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

    const host = ''

    try {
      const response = await fetch(`${host}/user`, {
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

  }


  async function getReports() {

    const host = ''

    try {
      const response = await fetch(`${host}/user`, {
        method: 'GET',
        headers: getAuth(),
      })
      const data = await response.json()
      reports.value = data.reports || []
    } catch (e) {
      console.error("Failed to fetch reports", e)
    }
  }


  async function getInReports() {

  }


  async function getOutReports() {

  }


  async function sendReport(report) {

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
    getProfile, signIn, createAcc, modifyAcc, generateEmailCode, verifyEmail, signOut, 
    findUser, getReviews, sendReview, getReports, getInReports, getOutReports, sendReport,
    showSuccess 
  }


})