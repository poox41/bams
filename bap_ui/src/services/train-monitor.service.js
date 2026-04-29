/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-12-27 10:05:44
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-07 16:38:05
 */
import ApiService from './api';

class TrainMonitorService {
  constructor() {
    this.api = ApiService;
  }

  /**
   * 获取训练相关的所有数据（CPU，GPU，内存，网络）
   * @param {String} spaceId
   * @param {String} projectId
   * @param {String} trainId
   * @param {Object} requestPara
   *  start {String}
   *  end {String}
   *  step {String}
   */
  async getTrainWatchingData(spaceId, podName, containerName, requestPara) {
    return this.api.get(`/spaces/${spaceId}/monitor/pod/${podName}/container/${containerName}`, requestPara);
    // return this.api.get(`/spaces/aa1ef62b-ac37-426d-9050-afd945bbeafc/monitor/pod/dap-server-dev-799fcbf58b-k4kzv/container/dap?start=1646638733.431&end=1646639033.431&step=1&_=1646636000535`);
  }

  /**
   * 获取GPU卡的训练相关的所有数据（CPU，GPU，内存，网络）
   * @param {String} spaceId
   * @param {String} projectId
   * @param {String} trainId
   * @param {Object} requestPara
   *  start {String}
   *  end {String}
   *  step {String}
   */
  async getGpuWatchingData(spaceId, projectId, trainId, requestPara) {
    return this.api.get(`/spaces/${spaceId}/projects/${projectId}/trains/${trainId}/train_gpu_monitor`, requestPara);
  }
}

export default new TrainMonitorService();
