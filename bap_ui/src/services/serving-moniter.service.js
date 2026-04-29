/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-24 14:43:55
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-07 15:21:36
 */
import APIService from './api';

class ServingMonitorService {
  constructor() {
    this.api = APIService;
  }

  /**
   * 获取serving监控
   * @param {String} spaceId
   * @param {String} servingId
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getServingMonitor(spaceId, pod_name, container_name, data) { // eslint-disable-next-line
    return this.api.get(`/spaces/${spaceId}/monitor/pod/${pod_name}/container/${container_name}`,data);
  }
}

export default new ServingMonitorService();
