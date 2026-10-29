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
    password: "",
    email: "",
    firstName: "",
    lastName: "",
})

const userVals = [
  { id: 1, text: 'Must have at least 5 characters', check: () => formData.username.length >= 5 },
]

const passVals = [
  { id: 2, text: 'Must have at least 16 characters', check: () => formData.password.length >= 16 },
  { id: 3, text: 'Must have 1 uppercase character', check: () => /[A-Z]/.test(formData.password) },
  { id: 4, text: 'Must have 1 lowercase character', check: () => /[a-z]/.test(formData.password) },
  { id: 5, text: 'Must have 1 number', check: () => /[0-9]/.test(formData.password) },
  { id: 6, text: 'Must have 1 special character', check: () => /[!#$%&*?:@/]/.test(formData.password) }
]

const firstNameVal = [
  { id: 7, text: 'Cannot be empty', check: () => formData.firstName.length >= 1 },
]

const lastNameVal = [
  { id: 8, text: 'Cannot be empty', check: () => formData.lastName.length >= 1 },
]

const emailVal = [
  { id: 9, text: 'Must be a valid Bridgewater College email address', check: () => /@eagles.bridgewater.edu/.test(formData.email) },
]

const userValsShown = computed(() => userVals.filter(r=>!r.check()))
const passValsShown = computed(() => passVals.filter(r=>!r.check()))
const firstValsShown = computed(() => firstNameVal.filter(r=>!r.check()))
const lastValsShown = computed(() => lastNameVal.filter(r=>!r.check()))
const emailValsShown = computed(() => emailVal.filter(r=>!r.check()))

const isFormValid = computed(() => userValsShown.value.length === 0 && passValsShown.value.length === 0 && firstValsShown.value.length === 0 && lastValsShown.value.length === 0 && emailValsShown.value.length === 0 )

const userExists = ref(false)

const handleCreate = async () => { 
  if (isFormValid.value) {
    const success = await store.createAcc({...formData})
    if (success) {
      store.showSuccess()
      router.push('/verify')
      userExists.value = false;
    } else {
      userExists.value = true;
    }
  }
}


</script>

<template>

<div class="flex justify-center gap-20">

<div class="flex justify-center items-center">

<div class="h-165 w-100 rounded-xl px-10 py-12 bg-[#ffc457] border-solid border-3 flex justify-center items-center">

    <div class="flex-row">

    <h1 class="text-2xl">Please Enter Your Creditionals</h1><br>
    <form>

        <label for="username">Username</label><br>
        <input v-model="formData.username" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="User123"><br><br>

        <label for="password">Password</label>
        <label class="switch ml-2">
            <input type="checkbox" v-model="showPass">
            <span class="slider"></span>
        </label><br>
        <input :type="showPass ? 'text' : 'password'" v-model="formData.password" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="*************"><br><br>

        <label for="email">Email Address</label><br>
        <input v-model="formData.email" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="jdoe@eagles.bridgewater.edu"><br><br>
        
        <label for="firstName">First Name</label><br>
        <input v-model="formData.firstName" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="John"><br><br>
        
        <label for="lastName">Last Name</label><br>
        <input v-model="formData.lastName" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="Doe"><br><br>
        
        <button @click.prevent="handleCreate" :disabled="!isFormValid" class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700">Create Account</button>
        <RouterLink to="/verify">Test Verify</RouterLink> <!--remove after testing-->
 
    </form>


    </div> 

</div>

</div>


<div>

    <h1 class="text-4xl text-black">Create Account</h1><br>

<div class="text-red-800 text-md">


    <ul>
        <li v-for="showing in userValsShown" :key="showing.id">{{ showing.text }}</li>
    </ul><br>

    <ul>
        <li v-for="showing in passValsShown" :key="showing.id">{{ showing.text }}</li>
    </ul><br>

    <ul>
        <li v-for="showing in emailValsShown" :key="showing.id">{{ showing.text }}</li>
    </ul><br>

    <ul>
        <li v-for="showing in firstValsShown" :key="showing.id">{{ showing.text }}</li>
    </ul><br>

    <ul>
        <li v-for="showing in lastValsShown" :key="showing.id">{{ showing.text }}</li>
    </ul><br>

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
