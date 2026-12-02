<script setup>
import NavBar from './NavBar.vue'

import { ref, reactive, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { useNotificationStore } from '@/stores/notificationStore'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const notificationStore = useNotificationStore()
const showPassword = ref(false)
const formData = reactive({
  username: '',
  email: '',
  password: '',
})

const errorMessage = ref('')

const isFormValid = computed(() => {
  return Object.values(formData).every(Boolean)
})

async function handleLogin() {
  if (!isFormValid.value) {
    errorMessage.value = 'Please fill in all fields.'
    return
  }
  errorMessage.value = ''
  try {
    const success = await userStore.signIn({ ...formData })

    if (success) {
      notificationStore.showSuccess('Signed in!')
      // go back to the page they tried to open before signing in, or home
      router.push(route.query.redirect || '/home')
    } else {
      errorMessage.value = userStore.errorState || 'Username or password is incorrect'
    }
  } catch (error) {
    errorMessage.value = 'Username or password is incorrect'
  }
}
</script>

<template>
  <NavBar />
  <main class="bg-[#fcd895] opacity-90 w-full p-20 flex-1">
    <div id="signIn-formItem" class="flex justify-center items-center gap-10">
      <div class="w-110 rounded-xl px-10 py-10 bg-[#ffc457] border-transparent border-3">
        <h1 class="text-3xl text-center mb-6">Please Enter Your Creditionals</h1>
        <form @submit.prevent="handleLogin" class="flex flex-col gap-3">
          <div>
            <label for="usernameInput">Username</label>
            <input
              id="usernameInput"
              v-model="formData.username"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              placeholder="User123"
            />
          </div>
          <div>
            <label for="emailInput">Email Address</label>
            <input
              id="emailInput"
              type="email"
              v-model="formData.email"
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
              v-model="formData.password"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              placeholder="●●●●●●●●●●●●●●●●"
            />
          </div>

          <span class="text-red-800 text-xs" v-if="errorMessage">{{ errorMessage }}</span>
          <button
            type="submit"
            class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 mt-2 hover:text-red-700 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:text-black"
          >
            {{ userStore.isLoading ? 'Signing in...' : 'Sign in' }}
          </button>
        </form>
      </div>
    </div>
  </main>
</template>

<style scoped>
#signIn-formItem {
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
