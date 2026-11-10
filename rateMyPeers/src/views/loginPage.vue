<script setup>

import {ref, reactive, computed} from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from '../stores/store.js'


const router = useRouter();
const route = useRoute();
const store = useStore();
const showPass = ref(false);
const formData = reactive({
    username: "",
    email: "",
    password: "",
})

const isFormFilled = computed(() => {
    return Object.values(formData).every(val => val.trim() !== '')
});

const userExists = ref(true)

const handleLogin = async () => {
    if (isFormFilled.value) {
        const success = await store.signIn({...formData})
        if (success) {
            store.showSuccess()
            userExists.value = true;
            router.push('/home')
        } else {
            userExists.value = false;
        }
    }
}

</script>

<template>

<div class="flex justify-center h-155">

<div class="h-130 w-100 rounded-xl px-10 py-12 bg-[#ffc457] border-solid border-3 flex justify-center items-center">

    <div class="flex-row">

    <h1 class="text-2xl">Please Enter Your Creditionals</h1><br>
    <form>

        <label for="username">Username</label><br>
        <input v-model="formData.username" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="User123"><br><br>

        <label for="email">Email</label><br>
        <input v-model="formData.email" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="jdoe@eagles.bridgewater.edu"><br><br>

        <label for="password">Password</label>
        <label class="switch ml-2">
            <input type="checkbox" v-model="showPass">
            <span class="slider"></span>
        </label><br><br>
        <input :type="showPass ? 'text' : 'password'" v-model="formData.password" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="*************"><br><br>

        <span v-if="!userExists" class="text-red-700 text-xs">*Username or Password is Incorrect*</span><br>
        <button @click.prevent="handleLogin" :disabled="!isFormFilled" class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700">Log In</button>
    </form>

    </div> 

</div>

</div>

</template>

<style scoped>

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
  transition: .4s;
  border-radius: 34px;
}

.slider:before {
  position: absolute;
  content: "";
  height: 14px; 
  width: 14px;
  left: 2px; 
  bottom: 2px;
  background-color: white;
  transition: .4s;
  border-radius: 50%;
}

input:checked + .slider {
  background-color: #bd1d1a;
}

input:checked + .slider:before {
  transform: translateX(12px); 
}

</style>
