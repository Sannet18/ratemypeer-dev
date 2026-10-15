import { createRouter, createWebHistory } from 'vue-router'

import Landing from '../views/landingPage.vue'
import CreateAcc from '../views/createAccPage.vue'
import Login from '../views/loginPage.vue'
import Home from '../views/homePage.vue'
import ViewAcc from '../views/viewAccPage.vue'
import NotFound from '../views/notFoundPage.vue'
import StudentPage from '../views/studentPage.vue'
import Review from '../views/review.vue'
import Report from '../views/reportTicket.vue'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: "landing", component: Landing },
    { path: '/signin', name: "login", component: Login },
    { path: '/signup', name: "createAcc", component: CreateAcc },
    { path: '/home', name: "home", component: Home, },
    { path: "/student", name: "studentPage", component: StudentPage,
      children: [
        {
          path: 'review', /*leaving a review on page, editing a review, or viewing reviews*/
          components: {
            "review": Review,
          }
        },
        {
          path: 'report', /*leaving a report on a page or review*/
          components: {
            "report": Report,
          }
        }
      ]
     },
    { path: '/account', name: "account", component: ViewAcc },
    { path: '/:pathMatch(.*)*', name: "notFound", component: NotFound },
  ],
})

export default router
