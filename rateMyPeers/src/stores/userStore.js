import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getAuth, setToken, removeToken } from '../../util/auth'

// Turns any error body the Django backend sends into one readable message.
// The backend sends errors in a few shapes:
//   { detail: "Incorrect current password." }          <- from the views
//   { username: ["Username already exists."] }          <- from serializer validation
//   { currentPassword: "Required to change email..." }  <- from serializer validate()
function readError(result, fallback) {
  if (!result) return fallback
  if (typeof result === 'string') return result
  if (result.detail) return result.detail
  if (result.message) return result.message

  const messages = Object.values(result.errors || result)
    .flat()
    .map((err) => (typeof err === 'string' ? err : err?.message || ''))
    .filter(Boolean)

  return messages.length ? messages.join(' ') : fallback
}

export const useUserStore = defineStore('userStore', () => {
  const currUser = ref({ id: null, username: null })

  const savedUser = localStorage.getItem('user')
  if (savedUser && savedUser !== '[object Object]') {
    try {
      currUser.value = JSON.parse(savedUser)
    } catch (e) {
      console.error('Storage parse error', e)
    }
  }

  const errorState = ref('')
  const isLoading = ref(false)
  const successMsg = ref('')

  const selectedStudent = ref(null)
  const searchResults = ref([])

  const isAuth = computed(() => !!currUser.value?.username)

  // every user has a role on the backend: 'user' or 'moderator'
  // (the server has to send `role` with the user, see public_user() in accounts/views.py)
  const isMod = computed(() => currUser.value?.role === 'moderator')

  const URL = 'http://100.74.0.42:8000/api'

  // keeps currUser and the saved copy in localStorage the same
  function saveUser(user) {
    currUser.value = user
    localStorage.setItem('user', JSON.stringify(user))
  }

  // shows a success message for 5 seconds
  function flashSuccess(msg) {
    successMsg.value = msg
    setTimeout(() => {
      successMsg.value = ''
    }, 5000)
  }

  // create a new account
  // POST /api/user -> 201 user | 400 { field: [msgs] } | 409 { detail }
  async function createUser(user) {
    errorState.value = ''
    successMsg.value = ''
    isLoading.value = true

    try {
      const response = await fetch(`${URL}/user`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(user),
      })

      const result = await response.json().catch(() => null)

      if (!response.ok) {
        // a taken username/email usually comes back as a 400 from the serializer,
        // so readError shows "Username already exists." instead of just "Validation Error"
        if (response.status === 400) {
          errorState.value = readError(result, 'Validation Error')
        } else if (response.status === 409) {
          errorState.value = readError(result, 'Username or email already exists.')
        } else if (response.status === 429) {
          errorState.value = 'Too many requests. Try again later.'
        } else {
          errorState.value = 'Server Error'
        }
        return false
      }

      flashSuccess('Account Created Successfully!')
      return result ?? true
    } catch (error) {
      errorState.value = 'Unable to connect to the server.'
      return false
    } finally {
      isLoading.value = false
    }
  }

  // log in
  // POST /api/user/login -> 200 { authToken, user } | 401 wrong details | 403 unverified/banned | 429
  async function signIn(user) {
    errorState.value = ''
    successMsg.value = ''
    isLoading.value = true

    try {
      const response = await fetch(`${URL}/user/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(user),
      })

      const result = await response.json().catch(() => null)

      if (!response.ok) {
        if (response.status === 401) {
          errorState.value = '*Invalid email address or password'
        } else if (response.status === 403) {
          // "Email not verified." / "Your account has been banned." / "This account is not active."
          errorState.value = readError(result, 'You cannot sign in with this account.')
        } else if (response.status === 400) {
          errorState.value = readError(result, 'Please fill in all fields.')
        } else if (response.status === 429) {
          errorState.value = 'Too many login attempts. Try again later.'
        } else {
          errorState.value = 'Server error'
        }
        return false
      }

      setToken(result.authToken)
      saveUser(result.user)
      return true
    } catch (error) {
      errorState.value = 'Unable to connect to the server.'
      return false
    } finally {
      isLoading.value = false
    }
  }

  // check the 6-digit code sent by email
  // POST /api/verify-email { email, code } -> 200 user | 400/404 { detail } | 429
  async function verifyEmail(data) {
    errorState.value = ''
    successMsg.value = ''
    isLoading.value = true

    try {
      const response = await fetch(`${URL}/verify-email`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      })

      const result = await response.json().catch(() => null)

      if (!response.ok) {
        if (response.status === 400) {
          errorState.value = readError(result, 'Code expired or invalid.')
        } else if (response.status === 404) {
          errorState.value = readError(result, 'Account not found.')
        } else if (response.status === 429) {
          errorState.value = 'Too many attempts. Try again later.'
        } else {
          errorState.value = 'Server Error'
        }
        return false
      }

      // if the person verifying is the one signed in, update their saved details
      if (result && currUser.value?.id && String(result.id) === String(currUser.value.id)) {
        saveUser({ ...currUser.value, ...result })
      }

      flashSuccess('Email verified!')
      return true
    } catch (error) {
      errorState.value = 'Unable to connect to the server.'
      return false
    } finally {
      isLoading.value = false
    }
  }

  // send a new verification code
  // POST /api/verify-email/resend { email } -> always 204 (or 429)
  async function resendVerification(email) {
    errorState.value = ''

    try {
      const response = await fetch(`${URL}/verify-email/resend`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email }),
      })

      if (response.status === 429) {
        errorState.value = 'Too many requests. Try again later.'
        return false
      }
      return response.ok
    } catch (error) {
      errorState.value = 'Unable to connect to the server.'
      return false
    }
  }

  function signOut() {
    currUser.value = { id: null, username: null }
    removeToken()
    localStorage.removeItem('user')
  }

  // edit account
  // PATCH /api/user -> 200 user | 400 { field: msg } | 401 | 403 { detail } | 409 { detail }
  // changing email needs currentPassword, and the server marks the new email as unverified
  async function modifyAcc(user) {
    errorState.value = ''
    successMsg.value = ''
    isLoading.value = true

    try {
      const response = await fetch(`${URL}/user`, {
        method: 'PATCH',
        headers: getAuth(),
        body: JSON.stringify(user),
      })

      const result = await response.json().catch(() => null)

      if (!response.ok) {
        if (response.status === 400) {
          errorState.value = readError(result, 'Validation Error')
        } else if (response.status === 401) {
          errorState.value = 'Please sign in again.'
        } else if (response.status === 403) {
          errorState.value = readError(result, 'Incorrect current password.')
        } else if (response.status === 409) {
          errorState.value = readError(result, 'Username or email already exists.')
        } else {
          errorState.value = 'Server Error'
        }
        return false
      }

      saveUser(result)
      flashSuccess('Account Modified Successfully!')
      return true
    } catch (error) {
      errorState.value = 'Unable to connect to the server.'
      return false
    } finally {
      isLoading.value = false
    }
  }

  // search students by name or username
  // GET /api/users?search=... -> [ { id, firstName, lastName, username, profilePhotoUrl } ]
  async function findUser(search) {
    if (!search.trim()) {
      searchResults.value = []
      return
    }

    errorState.value = ''
    successMsg.value = ''

    const url = `${URL}/users?limit=10&skip=0&search=${encodeURIComponent(search)}&sortBy=firstName:asc`

    try {
      const response = await fetch(url, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      })

      if (!response.ok) {
        searchResults.value = []
        errorState.value = 'Could not search for users.'
        return
      }

      const userArray = await response.json()
      searchResults.value = Array.isArray(userArray) ? userArray : []
    } catch (error) {
      console.error('SEARCH CRASHED:', error)
      searchResults.value = []
    }
  }

  // get the signed-in user's details
  // GET /api/user -> 200 { id, firstName, lastName, username, email, emailVerified, profilePhotoUrl, status }
  async function getProfile() {
    errorState.value = ''

    try {
      const response = await fetch(`${URL}/user`, {
        method: 'GET',
        headers: getAuth(),
      })

      const result = await response.json().catch(() => null)

      if (!response.ok) {
        errorState.value = readError(result, 'Could not fetch profile.')
        return null
      }

      saveUser(result)
      return result
    } catch (error) {
      errorState.value = 'Server connection failed.'
      return null
    }
  }

  // upload a profile photo
  // NOTE: the backend does not have this endpoint yet (no /api/profile-photo route).
  // ProfileView hides the photo button until PHOTO_UPLOAD_ENABLED is set to true.
  async function setPfp(file) {
    errorState.value = ''
    successMsg.value = ''

    const uploadData = new FormData()
    uploadData.append('photo', file)

    // let the browser set the multipart Content-Type
    const headers = getAuth()
    delete headers['Content-Type']

    try {
      const response = await fetch(`${URL}/profile-photo`, {
        method: 'PATCH',
        headers,
        body: uploadData,
      })

      // Django's 404 page is HTML, not JSON, so don't let .json() crash
      const result = await response.json().catch(() => null)

      if (!response.ok) {
        if (response.status === 404) {
          errorState.value = 'Photo upload is not available yet.'
        } else if (response.status === 413) {
          errorState.value = 'Image is too large (max 5 MB)'
        } else if (response.status === 400) {
          errorState.value = readError(result, 'Invalid file format (use png, jpg, or webp)')
        } else {
          errorState.value = 'Failed to upload profile photo'
        }
        return false
      }

      saveUser(result)
      flashSuccess('Profile photo updated')
      return true
    } catch (err) {
      errorState.value = 'Unable to connect to the server.'
      return false
    }
  }

  return {
    currUser,
    isAuth,
    isMod,
    errorState,
    isLoading,
    successMsg,
    selectedStudent,
    searchResults,
    createUser,
    signIn,
    verifyEmail,
    resendVerification,
    signOut,
    modifyAcc,
    findUser,
    getProfile,
    setPfp,
  }
})
