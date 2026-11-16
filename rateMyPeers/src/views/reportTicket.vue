<script setup>

import {ref, reactive, computed} from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from '../stores/store.js'


const router = useRouter();
const route = useRoute();
const store = useStore();
const formData = reactive({
    message: "",
})

const isFormFilled = computed(() => {
    return Object.values(formData).every(val => val.trim() !== '')
})

const handleReport = async () => { 
    const reviewId = route.query.reviewId
    if (!reviewId) return

    if (isFormFilled.value) {
        const success = await store.sendReport(reviewId, {...formData})
        if (success) {
            store.showSuccess()
            router.push('/student') /*sends back to reported student account */
        }
    }
}

</script>


<template>

<div class="flex justify-center h-155">

<div class="h-100 w-100 rounded-xl px-10 py-12 bg-[#ffc457] border-solid border-3 flex justify-center items-center">

    <div class="flex-row">

    <h1 class="text-2xl">Please Fill Out a Report Ticket</h1><br>
    <form>

        <label for="message">Reason for Report:</label><br>
        <textarea v-model="formData.message" class="bg-white rounded-xl h-40 w-80 mt-2 px-4 py-2" placeholder="This review is..."></textarea><br><br>


        <button @click.prevent="handleReport" :disabled="!isFormFilled" class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700">Submit Report</button>

    </form>

    </div> 

</div>

</div>

</template>

<style scoped></style>