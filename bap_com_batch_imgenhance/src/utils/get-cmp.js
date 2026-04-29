/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-06-02 14:09:25
 * @LastEditors: niudandan
 * @LastEditTime: 2021-09-24 13:55:09
 */
class PermissionModel {
  constructor(data, type) {
    this._data = data
    return this._table(this._data.role)
  }
  // 1 读2 创4 改8 删 10是否有权限
  // switch (role) {
  //   case 'visitor': rl = [1]; break
  //   case 'maintainer': rl = [1, 2]; break
  //   case 'administrator': rl = [1, 2, 4, 8, 11]; break
  //   case 'sa': rl = [1, 2, 4, 8, 9]; break
  // }
  _table(user) {
    const auth = {
      'cluster-manager': {
        cluster: [1, 2, 8],
        clusterSetting: [1, 2, 4, 8],
        policy: [1, 2, 4, 8],
        topo: [1],
        user: [],
        role: [],
        auth: []
      },
      'cluster-viewer': {
        cluster: [1],
        clusterSetting: [1],
        policy: [1],
        topo: [1],
        user: [],
        role: [],
        auth: []
      },
      'custom': {
        cluster: [1],
        clusterSetting: [1],
        policy: [1],
        topo: [1],
        user: [],
        role: [],
        auth: []
      },
      admin: {
        cluster: [1, 2, 8],
        clusterSetting: [1, 2, 4, 8],
        policy: [1, 2, 4, 8],
        topo: [1],
        user: [1, 2, 4, 8],
        role: [1, 2, 4, 8],
        auth: [1, 2, 8]
      }
    }
    return auth[user]
  }
}

export {
  PermissionModel
}
