<script setup>

import {ref, reactive, computed} from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter();
const route = useRoute();
const showPass = ref(false);
const formData = reactive({
    username: "",
    password: "",
    email: "",
    firstName: "",
    lastName: "",
})

</script>

<template>

<div class="flex justify-center items-center">

<div class="h-100 w-100 rounded-xl px-10 py-12 bg-[#ffc457] border-solid border-3 flex justify-center items-center">

    <div class="flex-row">

        <h3>profile picture</h3><br>

        <h1 class="text-2xl">Your Account</h1><br>

        <h3>Username: </h3>
        <h3>Password: </h3>
        <h3>Email: </h3>
        <h3>Name: </h3>
        

    </div> 

</div>

</div>

</template>

<style scoped></style>