/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 16:06:55
 * @LastEditors: mayako
 * @LastEditTime: 2020-03-05 16:01:47
 */
import { getParams } from '../src/utils'
const USER_MAP = {
  super_admin: {
    name: 'super_admin',
    user_id: '1',
    // access: ['super_admin', 'admin'],
    token: 'super_admin',
    avatar: 'https://file.iviewui.com/dist/a0e88e83800f138b94d2414621bd9704.png'
  },
  admin: {
    name: 'admin',
    user_id: '2',
    // access: ['admin'],
    token: 'admin',
    avatar: 'https://avatar.saraba1st.com/images/noavatar_small.gif',
    menu: [{
      name: 'app',
      path: '/app',
      icon: 'el-icon-edit'
    }, {
      name: 'apc',
      path: '/app/documentation',
      icon: 'el-icon-edit'
    }]
  }
}

export const login = (req) => {
  req = req.body
  return { token: USER_MAP[req.userName].token }
}

export const getUserInfo = (req) => {
  const params = getParams(req.url)
  return USER_MAP[params.token]
}

export const logout = req => null
