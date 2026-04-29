/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 11:36:47
 * @LastEditors: Tentel
 * @LastEditTime: 2022-05-07 09:45:27
 */
const getters = {
  token: state => state.paasUser.token,
  username: state => state.user.userInfo.username,
  oauthType: state => state.user.userInfo.oauthType,
  autoStyle: state => state.autoStyle
}
export default getters
