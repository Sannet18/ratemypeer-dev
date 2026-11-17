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
    { path: '/', name: "landing", meta: {guest: true }, component: Landing },
    { path: '/signin', name: "login", meta: {guest: true }, component: Login },
    { path: '/signup', name: "createAcc", component: CreateAcc },
    { path: '/verify', name: "verifyEmail", component: VerifyEmail },
    { path: '/home', name: "home", meta: {requiresAuth: true }, component: Home, },
    { path: "/student", name: "studentPage", meta: {requiresAuth: true }, component: StudentPage,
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
    { path: '/review', name: "reviewTicket", meta: {requiresAuth: true }, component: ReviewTicket},
    { path: '/report', name: "reportTicket", meta: {requiresAuth: true }, component: ReportTicket },
    { path: '/account', name: "account", meta: {requiresAuth: true }, component: ViewAcc,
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

/*router.beforeEach(async (to, from) => {
  const store = useStore()

  const hasToken = !!localStorage.getItem('authToken')
  const userAuth = store.currUser !== null || hasToken

  if (hasToken && !store.currUser) {
    await store.getProfile()
    if (!store.currUser) {
      localStorage.removeItem('authToken')
      return '/'
    }
  }

  if (to.meta.requiresAuth && !userAuth) {
    return '/'
  }

  if (to.meta.guest && userAuth) {
    return '/home'
  }
})*/

export default router
