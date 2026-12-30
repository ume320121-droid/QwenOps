
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: () => import('@/layouts/MainLayout.vue'),
      children: [
        {
          path: '',
          name: 'dashboard',
          component: () => import('@/views/Dashboard/index.vue'),
        },
        {
          path: 'history',
          name: 'history',
          component: () => import('@/views/History/index.vue'),
        },
        {
          path: 'diagnosis',
          name: 'diagnosis',
          component: () => import('@/views/Diagnosis/index.vue'),
        },
      ],
    },
  ],
})

export default router
