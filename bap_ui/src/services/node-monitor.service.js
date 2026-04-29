import ApiService from './api';

class NodeMonitorService {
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
   * 获取node节点
   * @param {String} currentTime
   */
  async getNodeInfo(currentTime) {
    return this.api.get(`/query?query=node_uname_info&time=${currentTime}`);
  }

  /**
   * GPU活跃率
   * @param {String} currentTime
   * @param {String} nodeIp
   */
  async getNodeGpuActiveRatio(nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=avg(DCGM_FI_DEV_GPU_UTIL{instance=~"${nodeIp}:.*"})&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * GPU使用数
   * @param {String} currentTime
   * @param {String} nodeIp
   */
  async getNodeGpuUsedCount(nodeIp, currentTime) { // eslint-disable-next-line
    let node = nodeIp.split(':')[0];
    return this.api.get(`/query?query=count(gpu_memory_util{instance=~"${node}.*"}>0)&time=${currentTime}`);
  }

  /**
   * GPU总数
   * @param {String} currentTime
   */
  async getNodeGpuTotalCount(nodeIp, currentTime) {
    return this.api.get(`/query?query=count(dcgm_gpu_utilization%7Binstance%3D%22${nodeIp}%22%7D)&time=${currentTime}`);
  }

  /**
   * CPU使用率
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeCpuUsedRatio(nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=100-avg(irate(node_cpu_seconds_total%7Bmode%3D%22idle%22%2Cinstance%3D%22${nodeIp}%22%7D%5B300s%5D))*100&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 内存(已使用内存)
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeUsedMemory(nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=node_memory_MemTotal_bytes%7Binstance%3D%22${nodeIp}%22%7D-node_memory_MemFree_bytes%7Binstance%3D%22${nodeIp}%22%7D-node_memory_Buffers_bytes%7Binstance%3D%22${nodeIp}%22%7D-node_memory_Cached_bytes%7Binstance%3D%22${nodeIp}%22%7D&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 内存（空闲内存）
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeFreeMemory(nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=node_memory_MemFree_bytes%7Binstance%3D%22${nodeIp}%22%7D&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 内存（缓存）
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeCacheMemory(nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=node_memory_Buffers_bytes%7Binstance%3D%22${nodeIp}%22%7D%2Bnode_memory_Cached_bytes%7Binstance%3D%22${nodeIp}%22%7D&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 网络(下载)
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeNetworkDownload(nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=sum(rate(node_network_receive_bytes_total%7Bdevice!~%22lo%22%2Cinstance%3D%22${nodeIp}%22%7D%5B300s%5D))&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 网络（上传）
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeNetworkUpload(nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=sum(rate(node_network_transmit_bytes_total%7Bdevice!~%22lo%22%2Cinstance%3D%22${nodeIp}%22%7D%5B300s%5D))&start=${startTime}3&end=${endTime}&step=${step}`);
  }

  /**
   * 硬盘（读）
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeDiskRead(nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=sum(rate(node_disk_read_bytes_total%7Binstance%3D%22${nodeIp}%22%7D%5B300s%5D))&start=${startTime}&end=${endTime}&step=${step}`);
  }

  /**
   * 硬盘（写）
   * @param {String} nodeIp
   * @param {String} startTime
   * @param {String} endTime
   * @param {Number} step
   */
  async getNodeDiskWrite(nodeIp, startTime, endTime, step) { // eslint-disable-next-line
    return this.api.get(`/query_range?query=sum(rate(node_disk_written_bytes_total%7Binstance%3D%22${nodeIp}%22%7D%5B300s%5D))&start=${startTime}&end=${endTime}&step=${step}`);
  }
}

export default new NodeMonitorService();
