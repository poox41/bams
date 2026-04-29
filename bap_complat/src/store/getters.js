/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 11:36:47
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-04 14:32:11
 */
const getters = {
  listSize: state => state.app.listSize,
  size: state => state.app.size,
  token: state => state.paasUser.token,
  autoStyle: state => state.autoStyle
}
export default getters
