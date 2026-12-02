<script setup>
import NavBar from './NavBar.vue'

import { ref, reactive, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useReportStore } from '@/stores/reportStore'
import { useNotificationStore } from '@/stores/notificationStore'

const router = useRouter()
const route = useRoute()
const reportStore = useReportStore()
const notificationStore = useNotificationStore()

const formData = reactive({
  reason: '',
})

const errorMessage = ref('')
const isSending = ref(false)

const isFormValid = computed(() => formData.reason.trim() !== '')

async function handleReport() {
  const reviewId = route.query.reviewId

  if (!reviewId) {
    errorMessage.value = 'No review was selected to report.'
    return
  }

  if (!isFormValid.value) {
    errorMessage.value = 'Please give a reason for the report.'
    return
  }

  errorMessage.value = ''
  isSending.value = true

  try {
    const success = await reportStore.sendReport(reviewId, { reason: formData.reason.trim() })

    if (success) {
      notificationStore.showSuccess('Report sent!')
      router.push('/student') // back to the reported student's page
    } else {
      errorMessage.value = 'Could not send the report. Please try again.'
    }
  } catch (error) {
    errorMessage.value = 'Could not send the report. Please try again.'
  } finally {
    isSending.value = false
  }
}
</script>

<template>
  <NavBar />
  <main class="bg-[#fcd895] opacity-90 w-full p-20 flex-1">
    <div id="report-formItem" class="flex justify-center items-center gap-10">
      <div
        class="w-110 rounded-xl px-10 py-10 bg-[#ffc457] border-solid border-transparent shadow-lg"
      >
        <h1 class="text-3xl text-center mb-6">Report a Review</h1>

        <form @submit.prevent="handleReport" class="flex flex-col gap-3">
          <div>
            <label for="reasonInput">Reason for Report</label>
            <textarea
              id="reasonInput"
              v-model="formData.reason"
              rows="6"
              class="field resize-none border border-transparent rounded-md p-2 w-full focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
              placeholder="This review is..."
            ></textarea>
          </div>

          <span class="text-red-800 text-xs" v-if="errorMessage">{{ errorMessage }}</span>

          <button
            type="submit"
            :disabled="!isFormValid || isSending"
            class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 mt-2 hover:text-red-700 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:text-black"
          >
            {{ isSending ? 'Sending...' : 'Submit Report' }}
          </button>

          <p class="text-sm text-center">
            Changed your mind?
            <RouterLink to="/student" class="underline hover:text-red-700">Go back</RouterLink>
          </p>
        </form>
      </div>
    </div>
  </main>
</template>

<style scoped>
#report-formItem {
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
