<script setup>

import { useStore } from '../stores/store.js'
const store = useStore();

</script>

<template>

<div class="flex justify-start">

<div class="w-[95%] rounded-xl px-10 py-8 mt-10 bg-[#ffc457] border-solid border-3 flex justify-start items-start">

    <div class="flex-row">

        <div class="flex gap-5">
            <h1 class="text-3xl">Review Title</h1>
            <RouterLink class="justify-self-end text-4xl mb-5 hover:text-white" to="/report">⚐</RouterLink> <!--send report info into the report-->
        </div>

        <div class="flex gap-5 mb-5">
            <p class="bg-red-400 rounded-xl px-3 py-1">{{ keyword1 }}1</p>
            <p class="bg-red-300 rounded-xl px-3 py-1">{{ keyword2 }}2</p>
            <p class="bg-red-500 rounded-xl px-3 py-1">{{ keyword3 }}3</p>
        </div>

        <p class="text-xl mb-5">Overall Rating: {{ stars }}</p>
        <!--<v-for star in stars>★</v-for> -->

        <p class="text-xl">Review: {{ review }}</p>

    </div> 

</div>

</div>

</template>

<style scoped></style>