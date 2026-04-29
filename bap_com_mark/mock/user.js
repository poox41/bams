/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-12 13:46:42
 * @LastEditors: mayako
 * @LastEditTime: 2021-07-28 13:50:48
 */

const tokens = {
  admin: {
    token: 'admin'
  },
  editor: {
    token: 'editor-token'
  }
}

const users = {
  'admin': {
    roles: ['admin'],
    introduction: 'I am a super administrator',
    avatar: 'https://wpimg.wallstcn.com/f778738c-e4f8-4870-b634-56703b4acafe.gif',
    name: 'Super Admin'
  },
  'editor-token': {
    roles: ['editor'],
    introduction: 'I am an editor',
    avatar: 'https://wpimg.wallstcn.com/f778738c-e4f8-4870-b634-56703b4acafe.gif',
    name: 'Normal Editor'
  }
}

export default [
  // user login
  {
    url: '/api/auth/login',
    type: 'post',
    response: (config) => {
      return "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJVc2VyIjp7InVzZXJfaWQiOiIxMDAwIiwidXNlcl9uYW1lIjoiYWRtaW4iLCJpc19hZG1pbiI6dHJ1ZSwidGVuYW50X2lkIjoiIiwidGVuYW50X25hbWUiOiIiLCJuYW1lc3BhY2VzIjoiZGVmYXVsdCx0ZXN0In0sImV4cCI6MTYyNzQzODkxMH0.oryx1QvVfZKGln8Zk47NJfb4e0yy0e2CtttjR-SdVCY"
    }
  },

  // get user info
  {
    url: '/api/auth/userinfo',
    type: 'post',
    response: (config) => {
      const { token } = config.query
      const info = users[token]
      return {"config":{"gateway_domain":"jxj11.dsm-office.dao.run"},"user":{"user_id":"1000","user_name":"admin","is_admin":true,"tenant_id":"","tenant_name":"","namespaces":"default,test","role":"rw"}}
    }
  },

  // user logout
  {
    url: '/vue-element-admin/user/logout',
    type: 'post',
    response: _ => ({
      code: 20000,
      data: 'success'
    })
  }
]
