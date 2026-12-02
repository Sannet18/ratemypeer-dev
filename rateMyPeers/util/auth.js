export function setToken(token) {
  localStorage.setItem('authToken', token)
}

export function getToken() {
  return localStorage.getItem('authToken')
}

export function removeToken() {
  localStorage.removeItem('authToken')
}

// Headers for requests that need the user to be logged in
export function getAuth() {
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${getToken()}`,
  }
}
