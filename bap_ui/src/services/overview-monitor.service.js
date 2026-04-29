import ApiService from './api';


class OverviewMonitorService {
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
      // 前后端不在同ip环境打包
      // const MONITOR_URL = `http://192.168.130.30:30909/api/v1`;
      const localNetPath = window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__ // eslint-disable-line
        ? window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__.substring(0, window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__.length - 1) // eslint-disable-line
        : '';
      const MONITOR_URL = window.__POWERED_BY_QIANKUN__ ? `${localNetPath}/prometheus/api/v1` : '/prometheus/api/v1' // eslint-disable-line
      api = ApiService.create(MONITOR_URL);
    }
    this.api = api;
  }

  /**
   * GPU活跃率
   * @param {String} currentTime
   */
  async getGpuActiveRatio(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=avg(DCGM_FI_DEV_GPU_UTIL)&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 节点数量
   * @param {String} currentTime
   */
  async getNodeCount(currentTime) {
    return this.api.get(`/query?query=sum(node_uname_info)&time=${currentTime}`);
  }

  /**
   * GPU使用数(mockup)
   * @param {String} currentTime
   */
  async getGpuUsedCount(currentTime) {
    return this.api.get(`/query?query=count(gpu_memory_util%3E0)&time=${currentTime}`);
  }

  /**
   * GPU总数（mockup）
   * @param {String} currentTime
   */
  async getGpuTotalCount(currentTime) {
    return this.api.get(`/query?query=count(dcgm_gpu_utilization)&time=${currentTime}`);
  }

  /**
   * CPU使用率
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getCpuUsedRatio(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`query_range?query=100-avg(irate(node_cpu_seconds_total%7Bmode%3D%22idle%22%7D%5B300s%5D))*100&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 内存(已使用内存)
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getUsedMemory(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`query_range?query=sum(node_memory_MemTotal_bytes)-sum(node_memory_MemFree_bytes)-sum(node_memory_Buffers_bytes)-sum(node_memory_Cached_bytes)&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 内存（空闲内存）
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getFreeMemory(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`query_range?query=sum(node_memory_MemFree_bytes)&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 内存（缓存）
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getCacheMemory(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`query_range?query=sum(node_memory_Buffers_bytes)%2Bsum(node_memory_Cached_bytes)&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 网络(下载)
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNetworkDownload(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`query_range?query=sum(rate(node_network_receive_bytes_total%7Bdevice!~%22lo%22%7D%5B300s%5D))&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 网络（上传）
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNetworkUpload(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`query_range?query=sum(rate(node_network_transmit_bytes_total%7Bdevice!~%22lo%22%7D%5B300s%5D))&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 硬盘（读）
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getDiskRead(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`query_range?query=sum(rate(node_disk_read_bytes_total%5B300s%5D))&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 硬盘（写）
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getDiskWrite(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`query_range?query=sum(rate(node_disk_written_bytes_total%5B300s%5D))&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 所有GPU的平均使用率
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getGpuUsedRatio(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=avg(dcgm_gpu_utilization)&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 所有GPU内存的平均使用率
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getGpuMemoryUsedRatio(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=floor(avg(gpu_memory_util))&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 所有GPU的平均能耗
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getGpuPowerUsed(startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=avg(dcgm_power_usage)&start=${startTime}&end=${endTime}&step=${step}`);
  }
}

export default new OverviewMonitorService();
