import { WORKBENCH_TYPE } from '../../config/constants';

const statusMap = {
  [WORKBENCH_TYPE.RUNNING]: '运行中',
  [WORKBENCH_TYPE.CREATING]: '创建中',
  [WORKBENCH_TYPE.STOP]: '已停止',
  [WORKBENCH_TYPE.FAIL]: '创建失败',
  [WORKBENCH_TYPE.INSUFFICIENT]: '资源不足',
};

export default function trainStatusFilter(status) {
  return statusMap[status] || '';
}
