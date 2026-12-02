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
const formData = reactive({
  email: '',
  code: '',
})

const isFormFilled = computed(() => {
  return Object.values(formData).every((val) => val.trim() !== '')
})

const handleVerify = async () => {
  notificationStore.showSuccess('email successfully verified!')
  if (isFormFilled.value) {
    const success = await userStore.verifyEmail({ ...formData })
    if (success) {
      notificationStore.showSuccess('email successfully verified!')
      router.push('/signin')
    }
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
              v-model="email"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              placeholder="jdoe@eagles.bridgewater.edu"
            />
          </div>
          <div>
            <label for="codeInput">Enter Verification Code</label>
            <input
              id="codeInput"
              v-model="formData.code"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              maxLength="6"
            />
          </div>

          <button
            @click.prevent="handleVerify"
            :disabled="!isFormFilled"
            class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700"
          >
            Verify Email
          </button>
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
