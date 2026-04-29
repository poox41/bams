/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-03-12 14:50:38
 * @LastEditors: mayako
 * @LastEditTime: 2021-09-08 17:08:55
 */
export default class InitMenu {
  constructor(data) {
    const menu = data
    const i = []
    i.push({
      name: 'ps',
      active: false,
      icon: 'el-icon-s-grid',
      path: 'self'
    })
    menu.forEach((element) => {
      i.push({
        name: element.name,
        path: element.path,
        icon: element.icon,
        active: element.active ? element.active : false
      })
    })
    return i
  }
}
export class InitCluster {
  constructor(data) {
    const clusters = data
    const i = []
    clusters.forEach((element) => {
      if (element.healthy === true) {
        i.push({
          cluster_id: element.cluster_id
        })
      }
    })
    return i
  }
}
