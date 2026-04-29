/*
 * @Description: 资源规格管理
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-14 10:08:58
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-02-15 10:45:30
 */
import APIService from './api';

class ResourceManagement {
  constructor() {
    this.api = APIService;
  }

  /**
   * 新增配额管理
   * @param {String} spaceId
   * @param {String} params
   */
  async createResource(params) {
    return this.api.post(`/quota/spec`, params);
  }

  /**
   * 获取配额管理列表
   * @param {String} params
   */
  async getResourceList(params) {
    return this.api.get(`/quota/spec`, params);
  }

  /**
   * 修改配额管理
   * @param {String} params
   */
  async editResource(params) {
    return this.api.put(`/quota/spec`, params);
  }

  /**
   * 获取配额管理详情
   * @param {String} specID
   */
  async getResourceDetail(specID) {
    return this.api.get(`/quota/spec/${specID}`);
  }

  /**
   * 删除配额管理
   * @param {String} specID
   */
  async deleteResource(specID) {
    return this.api.delete(`/quota/spec/${specID}`);
  }
}

export default new ResourceManagement();
