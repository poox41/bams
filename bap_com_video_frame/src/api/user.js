/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2021-07-27 14:01:19
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-05 14:15:32
 */
import request from '@/utils/request'

export function Login(data) {
  return new Promise((resolve, reject) => {
    resolve({
      data: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJVc2VyIjp7InVzZXJfaWQiOiIxMDAwIiwidXNlcl9uYW1lIjoiYWRtaW4iLCJpc19hZG1pbiI6dHJ1ZSwidGVuYW50X2lkIjoiIiwidGVuYW50X25hbWUiOiIiLCJuYW1lc3BhY2VzIjoiZGVmYXVsdCx0ZXN0In0sImV4cCI6MTYyNzQzODkxMH0.oryx1QvVfZKGln8Zk47NJfb4e0yy0e2CtttjR-SdVCY'
    })
  })
  // return request({
  //   url: `/api/auth/login`,
  //   method: 'post',
  //   data
  // })
}

export function GetInfo() {
  return request({
    url: `/api/mc/v1/auth/current-user`,
    method: 'get'
  })
}

export function logout() {
  return request({
    url: '/vue-element-admin/user/logout',
    method: 'post'
  })
}
