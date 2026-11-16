<script setup>

import {reactive} from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from '../stores/store.js'

const router = useRouter();
const route = useRoute();
const store = useStore();
const formData = reactive({
    revieweeId : String(store.selectedStudent?.id || ''),
    rating: 1,
    keywords: [],
    message: "",
})


const handleReview = async () => { 
    if (!formData.revieweeId || !formData.message.trim()) return

    const clean = {
        revieweeId: formData.revieweeId,
        rating: Number(formData.rating),
        keywords: formData.keywords.filter(k => k && k.trim() !== ''),
        message: formData.message.trim(),
    }
    const success = await store.sendReview(clean)
    if (success) {
        store.showSuccess()
        await store.getReviews(store.selectedStudent.id)
        router.push('/student') /*returns last student page w/ new review*/
    }
}


</script>

<template>

<div class="flex justify-center items-center">

<div class="h-170 w-110 rounded-xl px-10 py-4 bg-[#ffc457] border-solid border-3 flex justify-center items-center">

    <div class="flex-row">

    <h1 class="text-2xl">Leave A Review</h1><br>
    <form>

        <label for="keywords">Select 3 Keywords to Describe this Student</label><br>
        <select v-model="formData.keywords[0]" class="bg-white my-1 w-60">
            <option value="">Select a keyword</option>
            <option value="kind">kind</option> <!--will pull these from database - see below-->
            <!--<option v-for="kw in keywords" :disabled="formData.keywords.includes(kw) :key="kw" :value="kw">{{ kw }}</option>-->
        </select><br>
        <select v-model="formData.keywords[1]" class="bg-white my-1 w-60">
            <option value="">Select a keyword</option>
            <option value="punctual">punctual</option>
        </select><br>
        <select v-model="formData.keywords[2]" class="bg-white my-1 w-60">
            <option value="">Select a keyword</option>
            <option value="hardworker">hardworker</option>
        </select><br>


        <label for="rating">Overall Rating out of 5</label><br> <!--star system?-->
        <input type="number" min="1" max="5" v-model="formData.rating" class="bg-white"><br>

        <label for="message">Additional Information</label><br>
        <textarea v-model="formData.message" class="bg-white h-30 w-80"></textarea><br><br>


        <button @click.prevent="handleReview" class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700">Submit Review</button>

    </form>

    </div> 

</div>

</div>

</template>

<style scoped></style>