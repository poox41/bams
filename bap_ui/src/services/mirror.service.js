/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-09 15:07:39
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-19 11:27:36
 */
import ApiService from './api';

class MirrorService {
  constructor() {
    this.api = ApiService;
  }

  /**
   * get tfserving list
   * @param {String} spaceId
   */
  async list(spaceId, data) { // eslint-disable-next-line
    return this.api.get(`/spaces/${spaceId}/model_images/task/list`,data);
  }

  /**
   * get one tfserving detail
   * @param {String} spaceId
   * @param {String} servingId
   */
  async getServingDetail(spaceId, servingId) {
    return this.api.get(`/spaces/${spaceId}/model_images/task/${servingId}/detail`);
  }

  /**
   * get one tfserving log
   * @param {String} spaceId
   * @param {String} servingId
   */
  async getServingLog(spaceId, servingId, pod_name, container_name) {
    return this.api.get(`/spaces/${spaceId}/model_images/${servingId}/pod/${pod_name}/${container_name}/logs`);
  }

  /**
   * create a new serving
   * @param {String} spaceId
   * @param {Object} servingInfo
   *    {String} cpu
   *    {String} gpu
   *    {String} memory
   *    {String} description
   *    {String} model_path
   *    {String} name
   */
  async create(spaceId, servingInfo) {
    return this.api.post(`/spaces/${spaceId}/model_images/task`, servingInfo);
  }

  /**
   * delete a new serving
   * @param {String} spaceId
   * @param {String} servingId
   */
  async delete(spaceId, servingId) {
    // http://192.168.130.30:8081/v1/spaces/{space_id}/serving/{serving_id}
    return this.api.delete(`/spaces/${spaceId}/model_images/${servingId}/delete`);
  }

  async getPods(spaceId, servingId) {
    return this.api.get(`/spaces/${spaceId}/model_images/${servingId}/pods`);
  }

  async cancel(spaceId, servingId) {
    return this.api.put(`/spaces/${spaceId}/model_images/${servingId}/cancel`);
  }

  async stop(spaceId, servingId) {
    return this.api.put(`/spaces/${spaceId}/model_images/${servingId}/stop`);
  }

  async createWorkbench(spaceId, servingId, data) {
    return this.api.post(`/spaces/${spaceId}/model_images/task/${servingId}/workspace`, data);
  }

  async checkMirror(spaceId, data) {
    return this.api.post(`/${spaceId}/registry/check`, data);
  }
}

export default new MirrorService();
