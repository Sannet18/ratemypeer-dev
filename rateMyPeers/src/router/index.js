import { createRouter, createWebHistory } from 'vue-router'

import Landing from '../views/landingPage.vue'
import CreateAcc from '../views/createAccPage.vue'
import Login from '../views/loginPage.vue'
import VerifyEmail from '../views/verifyEmail.vue'
import Home from '../views/homePage.vue'
import ViewAcc from '../views/viewAccPage.vue'
import NotFound from '../views/notFoundPage.vue'
import StudentPage from '../views/studentPage.vue'
import ReviewTicket from '../views/reviewTicket.vue'
import Review from '../views/review.vue'
import ReportTicket from '../views/reportTicket.vue'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: "landing", component: Landing },
    { path: '/signin', name: "login", component: Login },
    { path: '/signup', name: "createAcc", component: CreateAcc },
    { path: '/verify', name: "verifyEmail", component: VerifyEmail },
    { path: '/home', name: "home", component: Home, },
    { path: "/student", name: "studentPage", component: StudentPage,
      children: [
        {
          path: '', /*leaving a review on page, editing a review, or viewing reviews*/
          name: "reviewStudent",
          components: {
            "review": Review,
          }
        },
      ]
    },
    { path: '/review', name: "reviewTicket", component: ReviewTicket},
    { path: '/report', name: "reportTicket", component: ReportTicket },
    { path: '/account', name: "account", component: ViewAcc,
      children: [
        {
          path: '', /*leaving a review on page, editing a review, or viewing reviews*/
          name: "reviewSelf",
          components: {
            "review": Review,
          }
        },
      ]
     },
    { path: '/:pathMatch(.*)*', name: "notFound", component: NotFound },
  ],
})

export default router
