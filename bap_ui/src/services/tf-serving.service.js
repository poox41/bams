/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-09 15:07:39
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-07 16:39:52
 */
import ApiService from './api';

class TFservingService {
  constructor() {
    this.api = ApiService;
  }

  /**
   * get tfserving list
   * @param {String} spaceId
   */
  async list(spaceId, data) { // eslint-disable-next-line
    return this.api.get(`/spaces/${spaceId}/model_service/task/list`,data);
  }

  /**
   * get one tfserving detail
   * @param {String} spaceId
   * @param {String} servingId
   */
  async getServingDetail(spaceId, servingId) {
    return this.api.get(`/spaces/${spaceId}/model_service/task/${servingId}/detail`);
  }

  /**
   * get one tfserving log
   * @param {String} spaceId
   * @param {String} servingId
   */
  async getServingLog(spaceId, servingId, pod_name, container_name) {
    return this.api.get(`/spaces/${spaceId}/model_service/${servingId}/pod/${pod_name}/${container_name}/logs`);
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
    return this.api.post(`/spaces/${spaceId}/model_service/task`, servingInfo);
  }

  /**
   * delete a new serving
   * @param {String} spaceId
   * @param {String} servingId
   */
  async delete(spaceId, servingId) {
    // http://192.168.130.30:8081/v1/spaces/{space_id}/serving/{serving_id}
    return this.api.delete(`/spaces/${spaceId}/model_service/${servingId}/delete`);
  }

  /**
   * update a new serving
   * @param {String} spaceId
   * @param {String} servingId
   */
  async patch(spaceId, servingId, data) {
    // http://192.168.130.30:8081/v1/spaces/{space_id}/serving/{serving_id}
    return this.api.patch(`/spaces/${spaceId}/serving/${servingId}`, data);
  }

  /**
   * tif图片转jpg
   * @param {String} spaceId
   */
  async tifToJpg(spaceId, param) {
    return this.api.post(`/spaces/${spaceId}/tif2jpg`, param);
  }

  async getPods(spaceId, servingId) {
    return this.api.get(`/spaces/${spaceId}/model_service/${servingId}/pods`);
  }

  async cancel(spaceId, servingId) {
    return this.api.put(`/spaces/${spaceId}/model_service/${servingId}/cancel`);
  }

  async stop(spaceId, servingId) {
    return this.api.put(`/spaces/${spaceId}/model_service/${servingId}/stop`);
  }

  async restart(spaceId, servingId) {
    return this.api.put(`/spaces/${spaceId}/model_service/${servingId}/restart`);
  }

  async createWorkbench(spaceId, servingId, data) {
    return this.api.post(`/spaces/${spaceId}/model_service/task/${servingId}/workspace`, data);
  }
}

export default new TFservingService();
