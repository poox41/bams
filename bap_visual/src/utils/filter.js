/**
 * 根据现有list，收集命名空间
 * @param {Array} arr
 */
export function filterNamespace(list) {
  var tempList = []
  var arr = []
  if (list) {
    list.forEach((i) => {
      tempList.push(i.namespace)
    })
    arr = [...new Set(tempList)]
  }
  return arr
}

/**
 * 根据现有list，收集灰度发布状态
 * @param {Array} arr
 */
export function filterGrayStatus(list) {
  var tempList = []
  var arr = []
  if (list) {
    list.forEach((i) => {
      // un_deploy 未部署 deploying 部署中 deploy_success 部署成功
      //  deploy_fail 部署失败 deploy_complete 部署策略已下发
      tempList.push(i.release_status)
    })
    arr = [...new Set(tempList)]
  }
  return arr
}
