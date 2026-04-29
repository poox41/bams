/*
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2021-05-18 10:35:43
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-05-25 16:22:22
 */

// 灰色任务类型
const TASK_TYPE_LIST = [
  { name: '金丝雀发布', value: 'canary' },
  { name: '蓝绿发布', value: 'blue-green' }
]
// 灰色任务部署步骤条
const DEPLOY_CANARY_TASK_STEP_LIST = ['部署灰度版本', '查看部署状态', '配置灰度策略', '监测灰度状态']
const DEPLOY_BLUE_GREEN_TASK_STEP_LIST = ['部署灰度版本', '查看部署状态', '监测灰度状态']

// 灰度任务发布状态：汉化--CTC：convert into Chinese
export default function CICGrayTaskStatus(taskStatus) {
  const data = new Map([
    ['un_deploy', '未部署'],
    ['deploying', '部署中'],
    ['deploy_success', '部署成功'],
    ['deploy_complete', '部署策略已下发'],
    ['deploy_fail', '部署失败'],
    ['default', '未定义']
  ])
  return data.get(taskStatus) ? data.get(taskStatus) : data.get('default')
}

/** 灰度任务发布状态列表
 * TODO: 暂时前端写死 后端说出接口比较麻烦
 *  */
const GRAY_STATUS_LIST = [
  { value: 'un_deploy', name: '未部署' },
  { value: 'deploying', name: '部署中' },
  { value: 'deploy_success', name: '部署成功' },
  { value: 'deploy_fail', name: '部署失败' },
  { value: 'deploy_complete', name: '部署策略已下发' }
]

export {
  TASK_TYPE_LIST,
  DEPLOY_CANARY_TASK_STEP_LIST,
  DEPLOY_BLUE_GREEN_TASK_STEP_LIST,
  GRAY_STATUS_LIST
}
