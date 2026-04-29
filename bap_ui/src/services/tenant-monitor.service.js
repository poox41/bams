/*
 * @Description: 租户监控/资源任务管理
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-15 13:49:19
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-11 13:47:35
 */
import APIService from './api';

class TenantMonitor {
  constructor() {
    this.api = APIService;
  }

  /**
   * 资源任务统计
   * @param {String} spaceId
   * @param {String} params
   */
  async getResourceTask(spaceId) {
    return this.api.get(`/spaces/${spaceId}/resources_task`);
  }

  /**
   * 查询任务列表
   * @param {String} params
   */
  async getResourceList(spaceId, params) {
    return this.api.get(`/spaces/${spaceId}/task`, params);
  }

  /**
   * 操作任务
   * @param {String} spaceId
   * @param {String} taskId
   */
  async editResourceTask(spaceId, taskId, params) {
    return this.api.put(`/spaces/${spaceId}/task/${taskId}`, params);
  }

  /**
   * 获取各任务详情
   * @param {String} spaceId
   */
  async getJumpInfo(spaceId, params) {
    return this.api.get(`/spaces/${spaceId}/jump_info`, params);
  }
}

export default new TenantMonitor();
