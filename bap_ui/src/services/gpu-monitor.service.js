/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-09 15:07:39
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-10 14:40:08
 */
import ApiService from './api';

class GpuMonitorService {
  constructor() {
    let api = '';
    if (process.env.NODE_ENV === 'development') {
      // 公司环境
      const MONITOR_URL = `${process.env.VUE_APP_API_MONITOR}/prometheus/api/v1`;
      // 超算本地测试
      // const MONITOR_URL = `${process.env.VUE_APP_API_CHAOSUAN}/prometheus/api/v1`;
      api = ApiService.create(MONITOR_URL);
    } else {
      // const MONITOR_URL = `/prometheus/api/v1`;
      const localNetPath = window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__ // eslint-disable-line
        ? window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__.substring(0, window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__.length - 1) // eslint-disable-line
        : '';
      const MONITOR_URL = window.__POWERED_BY_QIANKUN__ ? `${localNetPath}/prometheus/api/v1` : '/prometheus/api/v1' // eslint-disable-line
      // 前后端不在同ip环境打包
      // const MONITOR_URL = `http://192.168.130.30:30909/api/v1`;
      api = ApiService.create(MONITOR_URL);
    }
    this.api = api;
  }

  /**
   * 获取存在GPU卡的node节点
   * @param {String} currentTime
   */
  async getGpuNodeList(currentTime) {
    // http://192.168.130.30:30909/api/v1/query?query=dcgm_gpu_utilization&time=1574761499.829&_=1574761499483
    return this.api.get(`/query?query=DCGM_FI_DEV_GPU_UTIL&time=${currentTime}`);
  }

  /**
   * 获取某个node节点所有GPU卡的使用率
   * @param {String} params
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeGpuUsedRatio(params, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=${params}&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 获取某个node节点所有GPU卡的内存使用率
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeGpuMemoryUsedRatio(params, startTime, endTime, step) { // eslint-disable-next-line
    // const node = nodeIp.split(':')[0];
    return this.api.get(`/query_range?query=${params}&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 获取某个node节点所有GPU卡的能耗
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeGpuPowerUsed(params, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=${params}&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 获取某个node节点所有GPU卡的温度
   * @param {String} nodeIp
   * @param {Number} currentTime
   * @param {Number} previousTime
   * @param {Number} step
   */
  async getNodeTemperature(params, startTime, endTime, step) {
    // http://192.168.130.30:30909/api/v1/query_range?query=dcgm_gpu_temp{instance="192.168.130.31:9100"}&start=1574757463.52&end=1574761063.52&step=14
    return this.api.get(`/query_range?query=${params}&start=${startTime}&end=${endTime}&step=${step}`);
  }
}

export default new GpuMonitorService();
