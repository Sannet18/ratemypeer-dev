<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { useNotificationStore } from '@/stores/notificationStore'
import NavBar from './NavBar.vue'

const userStore = useUserStore()
const notificationStore = useNotificationStore()
const router = useRouter()

const firstName = ref('')
const lastName = ref('')
const username = ref('')
const email = ref('')
const password = ref('')
const confirmPassword = ref('')
const termsAccepted = ref(false)

const firstNameRules = computed(() => ({
  notEmpty: firstName.value.trim().length > 0,
  lettersOnly: /^[A-Za-z]+$/.test(firstName.value.trim()),
}))

const lastNameRules = computed(() => ({
  notEmpty: lastName.value.trim().length > 0,
  lettersOnly: /^[A-Za-z]+$/.test(lastName.value.trim()),
}))

const usernameRules = computed(() => ({
  length: username.value.length >= 5,
  startsLetter: /^[A-Za-z]/.test(username.value),
  lettersNumbers: /^[A-Za-z0-9]+$/.test(username.value),
}))

const emailRules = computed(() => ({
  bridgewater: /^[^\s@]+@eagles\.bridgewater\.edu$/.test(email.value.trim()),
}))

const passwordRules = computed(() => ({
  length: password.value.length >= 16,
  uppercase: /[A-Z]/.test(password.value),
  lowercase: /[a-z]/.test(password.value),
  number: /\d/.test(password.value),
  special: /[^A-Za-z0-9]/.test(password.value),
}))

const confirmPasswordRules = computed(() => ({
  match: confirmPassword.value.trim().length > 0 && confirmPassword.value === password.value,
}))

const termsRules = computed(() => ({
  accepted: termsAccepted.value === true,
}))

const firstNameValid = computed(() =>
  Object.values(firstNameRules.value).every((val) => {
    if (typeof val === 'string') {
      return val.trim() !== ''
    }
    return val
  }),
)
const lastNameValid = computed(() => Object.values(lastNameRules.value).every(Boolean))
const usernameValid = computed(() => Object.values(usernameRules.value).every(Boolean))
const emailValid = computed(() => Object.values(emailRules.value).every(Boolean))
const passwordValid = computed(() => Object.values(passwordRules.value).every(Boolean))
const confirmPasswordValid = computed(() =>
  Object.values(confirmPasswordRules.value).every(Boolean),
)
const termsValid = computed(() => Object.values(termsRules.value).every(Boolean))

const allValid = computed(
  () =>
    firstNameValid.value &&
    lastNameValid.value &&
    usernameValid.value &&
    emailValid.value &&
    passwordValid.value &&
    confirmPasswordValid.value &&
    termsValid.value,
)

const apiError = ref('')
const showPassword = ref(false)

async function createAccount() {
  if (!allValid.value || userStore.isLoading) return
  apiError.value = ''

  try {
    const success = await userStore.createUser({
      firstName: firstName.value.trim(),
      lastName: lastName.value.trim(),
      username: username.value.trim(),
      email: email.value.trim(),
      password: password.value,
      confirmPassword: confirmPassword.value,
      termsAccepted: termsAccepted.value,
    })

    if (success) {
      notificationStore.showSuccess('Account created!')
      router.push('/verify')
    }
  } catch (error) {
    apiError.value = error.message || 'Something went wrong'
  }
}
</script>

<template>
  <NavBar />
  <main class="bg-[#fcd895] opacity-90 w-full p-20 flex-1">
    <div id="form-item" class="flex justify-center items-center gap-10">
      <!-- form -->
      <div class="w-110 rounded-xl px-10 py-10 bg-[#ffc457] border-transparent shadow-lg border-3">
        <h1 class="text-3xl text-center mb-6">Create Account</h1>

        <form @submit.prevent="createAccount" class="flex flex-col gap-3">
          <div class="flex gap-4">
            <div class="flex-1">
              <label for="firstNameInput">First Name</label>
              <input
                id="firstNameInput"
                v-model="firstName"
                class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
                placeholder="John"
              />
            </div>
            <div class="flex-1">
              <label for="lastNameInput">Last Name</label>
              <input
                id="lastNameInput"
                v-model="lastName"
                class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
                placeholder="Doe"
              />
            </div>
          </div>

          <div>
            <label for="usernameInput">Username</label>
            <input
              id="usernameInput"
              v-model="username"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              placeholder="User123"
            />
          </div>

          <div>
            <label for="emailInput">Email Address</label>
            <input
              id="emailInput"
              type="email"
              v-model="email"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              placeholder="jdoe@eagles.bridgewater.edu"
            />
          </div>

          <div>
            <label for="passwordInput">Password</label>
            <label class="switch float-right">
              <input type="checkbox" v-model="showPassword" />
              <span class="slider"></span>
            </label>
            <input
              id="passwordInput"
              :type="showPassword ? 'text' : 'password'"
              v-model="password"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              placeholder="●●●●●●●●●●●●●●●●"
            />
          </div>

          <div>
            <label for="confirmPasswordInput">Confirm Password</label>
            <input
              id="confirmPasswordInput"
              :type="showPassword ? 'text' : 'password'"
              v-model="confirmPassword"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              placeholder="●●●●●●●●●●●●●●●●"
            />
          </div>

          <label class="flex items-center gap-2 text-sm">
            <input type="checkbox" v-model="termsAccepted" />
            I accept the Terms of Service and Privacy Policy
          </label>

          <button
            type="submit"
            @keyup.enter="createAccount"
            :disabled="!allValid || userStore.isLoading"
            class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 mt-2 hover:text-red-700 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:text-black"
          >
            {{ userStore.isLoading ? 'Creating...' : 'Create Account' }}
          </button>

          <p v-if="apiError" class="text-red-700 text-sm text-center">{{ apiError }}</p>

          <p class="text-sm text-center">
            Already have an account?
            <RouterLink to="/signin" class="underline hover:text-red-700">Log in</RouterLink>
          </p>
        </form>
      </div>

      <!-- rules: only groups that still have problems are shown, each rule turns green when met -->
      <div class="w-72 text-red-800 text-sm">
        <div>
          <span class="font-semibold">First Name</span>
          <ul>
            <li :class="{ valid: firstNameRules.notEmpty }">Must not be empty</li>
            <li :class="{ valid: firstNameRules.lettersOnly }">Letters only</li>
          </ul>
        </div>

        <div>
          <span class="font-semibold">Last Name</span>
          <ul>
            <li :class="{ valid: lastNameRules.notEmpty }">Must not be empty</li>
            <li :class="{ valid: lastNameRules.lettersOnly }">Letters only</li>
          </ul>
        </div>

        <div>
          <span class="font-semibold">Username</span>
          <ul>
            <li :class="{ valid: usernameRules.length }">Must have at least 5 characters</li>
            <li :class="{ valid: usernameRules.startsLetter }">Must begin with a letter</li>
            <li :class="{ valid: usernameRules.lettersNumbers }">
              Can only contain letters and numbers
            </li>
          </ul>
        </div>

        <div>
          <span class="font-semibold">Email</span>
          <ul>
            <li :class="{ valid: emailRules.bridgewater }">
              Must be a valid &#64;eagles.bridgewater.edu address
            </li>
          </ul>
        </div>

        <div>
          <span class="font-semibold">Password</span>
          <ul>
            <li :class="{ valid: passwordRules.length }">Must have at least 16 characters</li>
            <li :class="{ valid: passwordRules.uppercase }">Must have 1 uppercase character</li>
            <li :class="{ valid: passwordRules.lowercase }">Must have 1 lowercase character</li>
            <li :class="{ valid: passwordRules.number }">Must have 1 number</li>
            <li :class="{ valid: passwordRules.special }">Must have 1 special character</li>
          </ul>
        </div>

        <div>
          <span class="font-semibold">Confirm Password</span>
          <ul>
            <li :class="{ valid: confirmPasswordRules.match }">Must match password</li>
          </ul>
        </div>

        <div>
          <span class="font-semibold">Terms</span>
          <ul>
            <li :class="{ valid: termsRules.accepted }">Must accept the terms</li>
          </ul>
        </div>
      </div>
    </div>
  </main>
</template>
<style scoped>
#form-item {
  /* display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px; */
  padding: 100px;
}

.field {
  display: block;
  box-sizing: border-box;
  width: 100%;
  margin-top: 4px;
  padding: 6px 14px;
  border-radius: 12px;
  background-color: white;
}

ul {
  list-style: disc;
  padding-left: 18px;
  margin: 3px 0 10px;
}

.valid {
  color: green;
}

.switch {
  position: relative;
  display: inline-block;
  width: 30px;
  height: 18px;
}

.switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #ccc;
  transition: 0.4s;
  border-radius: 34px;
}

.slider:before {
  position: absolute;
  content: '';
  height: 14px;
  width: 14px;
  left: 2px;
  bottom: 2px;
  background-color: white;
  transition: 0.4s;
  border-radius: 50%;
}

input:checked + .slider {
  background-color: #bd1d1a;
}

input:checked + .slider:before {
  transform: translateX(12px);
}
</style>
