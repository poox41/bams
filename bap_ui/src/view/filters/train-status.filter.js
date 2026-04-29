import { TRAIN_TYPE } from '../../config/constants';

const statusMap = {
  [TRAIN_TYPE.FAIL]: '训练失败',
  [TRAIN_TYPE.DONE]: '训练成功',
  [TRAIN_TYPE.RUN]: '训练运行中',
  [TRAIN_TYPE.READY]: '等待运行',
  [TRAIN_TYPE.STOP]: '训练停止中',
  [TRAIN_TYPE.CREATE]: '训练创建中',
  [TRAIN_TYPE.PENDING]: '训练创建中',
  [TRAIN_TYPE.INSUFFICIENT]: '资源不足，排队中',
};

export default function trainStatusFilter(status) {
  return statusMap[status] || '';
}
