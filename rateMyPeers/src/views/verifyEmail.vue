<script setup>
import NavBar from './NavBar.vue'

import { ref, reactive, computed, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { useNotificationStore } from '@/stores/notificationStore'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const notificationStore = useNotificationStore()

const formData = reactive({ email: route.query.email || '', code: '' })

const errorMessage = ref('')

const isFormFilled = computed(() => {
  return Object.values(formData).every((val) => val.trim() !== '')
})

function cleanCode() {
  formData.code = formData.code.replace(/\D/g, '').slice(0, 6)
  errorMessage.value = ''
}

const handleVerify = async () => {
  if (!isFormFilled.value || userStore.isLoading) return
  errorMessage.value = ''

  const success = await userStore.verifyEmail({
    email: formData.email.trim(),
    code: formData.code.trim(),
  })

  if (success) {
    notificationStore.showSuccess('Email successfully verified!')

    router.push(userStore.isAuth ? '/account' : '/signin')
  } else {
    errorMessage.value = userStore.errorState || 'Could not verify your email.'
  }
}

const COOLDOWN = 60 // seconds to wait before resending again
const cooldownLeft = ref(0)
const isResending = ref(false)
let timer = null

function startCooldown() {
  cooldownLeft.value = COOLDOWN
  clearInterval(timer)
  timer = setInterval(() => {
    cooldownLeft.value--
    if (cooldownLeft.value <= 0) clearInterval(timer)
  }, 1000)
}

onUnmounted(() => clearInterval(timer))

async function handleResend() {
  if (!formData.email.trim()) {
    errorMessage.value = 'Enter your email address first.'
    return
  }

  errorMessage.value = ''
  isResending.value = true
  const success = await userStore.resendVerification(formData.email.trim())
  isResending.value = false

  if (success) {
    notificationStore.showSuccess('If that email needs verifying, a new code is on its way.')
    formData.code = ''
    startCooldown()
  } else {
    errorMessage.value = userStore.errorState || 'Could not send a new code.'
  }
}
</script>

<template>
  <NavBar />
  <main class="bg-[#fcd895] opacity-90 w-full p-20 flex-1">
    <div id="Verify-form-item" class="flex justify-center items-center gap-10">
      <div class="w-110 rounded-xl px-10 py-10 bg-[#ffc457] border-transparent border-3">
        <h1 class="text-2xl">Please Verify Your Email</h1>
        <form @submit.prevent="handleVerify" class="flex flex-col gap-3">
          <div>
            <label for="emailInput">Email Address</label>
            <input
              id="emailInput"
              type="email"
              v-model="formData.email"
              @input="errorMessage = ''"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              placeholder="jdoe@eagles.bridgewater.edu"
            />
          </div>
          <div>
            <label for="codeInput">Enter Verification Code</label>
            <input
              id="codeInput"
              v-model="formData.code"
              @input="cleanCode"
              inputmode="numeric"
              autocomplete="one-time-code"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              maxLength="6"
              placeholder="123456"
            />
          </div>

          <span v-if="errorMessage" class="text-red-800 text-xs">{{ errorMessage }}</span>

          <button
            type="submit"
            :disabled="!isFormFilled || userStore.isLoading"
            class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:text-black"
          >
            {{ userStore.isLoading ? 'Verifying...' : 'Verify Email' }}
          </button>

          <!-- resend: waits 60s between sends (the backend allows 5 per hour) -->
          <p class="text-sm text-center">
            Didn't get a code?
            <button
              type="button"
              @click="handleResend"
              :disabled="isResending || cooldownLeft > 0"
              class="underline hover:text-red-700 cursor-pointer disabled:no-underline disabled:cursor-not-allowed disabled:hover:text-black"
            >
              {{
                isResending
                  ? 'Sending...'
                  : cooldownLeft > 0
                    ? `Resend in ${cooldownLeft}s`
                    : 'Resend code'
              }}
            </button>
          </p>
        </form>
      </div>
    </div>
  </main>
</template>

<style scoped>
#Verify-form-item {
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
</style>
