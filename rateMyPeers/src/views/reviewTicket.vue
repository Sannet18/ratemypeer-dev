<script setup>

import {ref, reactive, computed} from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from '../stores/store.js'

const router = useRouter();
const route = useRoute();
const store = useStore();
const formData = reactive({
    keyword1: "",
    keyword2: "",
    heyword3: "",
    rating1: null,
    rating2: null,
    rating3: null,
    rating4: null,
    sentenceReview: "",
})

const isFormFilled = computed(() => {
    return Object.values(formData).every(val => val.trim() !== '')
})

const handleReview = async () => { 
    store.showSuccess()
    if (isFormFilled.value) {
        const success = await store.sendReport({...formData})
        if (success) {
            store.showSuccess()
            router.push('/student') /*last student page w/ new review*/
        }
    }
}


</script>

<template>

<div class="flex justify-center items-center">

<div class="h-170 w-110 rounded-xl px-10 py-4 bg-[#ffc457] border-solid border-3 flex justify-center items-center">

    <div class="flex-row">

    <h1 class="text-2xl">Your Review for [student name]</h1><br>
    <form>

        <label for="keywords">Select 3 Keywords to Describe this Student</label><br>
        <select v-model="formData.keyword1" class="bg-white my-1 w-60">
            <option>option 1</option> <!--some list of keywords using v-for, if selected on one not available on others-->
            <option>option 2</option>
        </select><br>
        <select v-model="formData.keyword2" class="bg-white my-1 w-60">
            <option>option 1</option>
            <option>option 2</option>
        </select><br>
        <select v-model="formData.keyword3" class="bg-white my-1 w-60">
            <option>option 1</option>
            <option>option 2</option>
        </select><br>


        <label for="rating1">...out of 5</label><br> <!--star system?-->
        <input type="number" min="1" max="5" v-model="formData.rating1" class="bg-white"><br>

        <label for="rating2">... out of 5</label><br>
        <input type="number" min="1" max="5" v-model="formData.rating2" class="bg-white"><br>

        <label for="rating3">... out of 5</label><br>
        <input type="number" min="1" max="5" v-model="formData.rating3" class="bg-white"><br>

        <label for="rating4">Overall out of 5</label><br>
        <input type="number" min="1" max="5" v-model="formData.rating4" class="bg-white"><br>

        <label for="sentenceReview">Additional Information</label><br>
        <textarea v-model="formData.sentenceReview" class="bg-white h-30 w-80"></textarea><br><br>


        <button @click.prevent="handleReview" :disabled="!isFormFilled" class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700">Submit Review</button>

    </form>

    </div> 

</div>

</div>

</template>

<style scoped></style>