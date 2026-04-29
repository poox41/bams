import { SERVING_TYPE } from '../../config/constants';

const statusMap = {
  [SERVING_TYPE.RUNNING]: '运行中',
  [SERVING_TYPE.CREATING]: '创建中',
  [SERVING_TYPE.STOP]: '已停止',
  [SERVING_TYPE.FAIL]: '创建失败',
  [SERVING_TYPE.INSUFFICIENT]: '资源不足',
};

export default function trainStatusFilter(status) {
  return statusMap[status] || '';
}
