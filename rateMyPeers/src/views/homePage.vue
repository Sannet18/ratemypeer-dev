<script setup></script>

<template>

<!--remove after testing-->
<RouterLink to="/student">Test Student Page</RouterLink><br>
<RouterLink to="/review">Test Review Ticket</RouterLink><br>
<RouterLink to="/report">Test Report Ticket</RouterLink><br>

    <div class="h-full w-full grid grid-cols-4 grid-rows-2">

        <div class="col-span-3 row-span-2">
            <h1>
                <a class="hover:text-red-700">Homework Help</a><br>
                <a class="hover:text-red-700">Scheduling</a><br>
                <a class="hover:text-red-700">Planning</a><br>
            </h1>
        </div>

        <div class="col-span-1 row-span-1">
            <h1>Best Student of the Week</h1>
        </div>

         <div class="col-span-1 row-span-1">
            <h1>Worst Student of the Week</h1>
        </div>



        

    
    </div>


</template>

<style scoped></style>
