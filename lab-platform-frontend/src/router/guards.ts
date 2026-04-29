import type { Router } from 'vue-router'
import { ROUTE_NAMES } from '@/constants/route-names'
import { getAccessToken, getUserRole } from '@/utils/storage'

type AppRole = 'student' | 'admin' | null

function redirectByRole(role: AppRole) {
  if (role === 'admin') {
    return { name: ROUTE_NAMES.ADMIN_OVERVIEW }
  }
  return { name: ROUTE_NAMES.STUDENT_HOME }
}

export function setupRouterGuards(router: Router) {
  router.beforeEach((to, _from, next) => {
    const token = getAccessToken()
    const role = getUserRole()

    if (to.meta.public) {
      if (to.name === ROUTE_NAMES.LOGIN && token && role) {
        next(redirectByRole(role))
        return
      }
      next()
      return
    }

    if (to.meta.requiresAuth && !token) {
      next({ name: ROUTE_NAMES.LOGIN })
      return
    }

    if (to.meta.role && role && to.meta.role !== role) {
      next(redirectByRole(role))
      return
    }

    next()
  })

  router.afterEach((to) => {
    const title = typeof to.meta.title === 'string' ? to.meta.title : '平台'
    document.title = `${title} - 产教融合实验教学与虚拟仿真平台`
  })
}
