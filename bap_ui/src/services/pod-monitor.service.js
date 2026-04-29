import APIService from './api';

class PodMonitorService {
  constructor() {
    this.api = APIService;
  }

  /**
   * 节点每个gpu运行的pod数量
   * @param {String} spaceId
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeGpuPodCount(spaceId, nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    const node = nodeIp.split(':')[0];
    return this.api.get(`/spaces/${spaceId}/monitor/node/${node}?start=${startTime}&end=${endTime}&step=${step}`);
  }
}

export default new PodMonitorService();
