/*
 * @Description: 模型训练
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-12-27 10:05:44
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-26 09:56:52
 */
import APIService from './api';

class ProjectService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of projects
   * @param {String} spaceId
   */
  async list(spaceId, params) {
    return this.api.get(`/spaces/${spaceId}/trains`, params);
  }

  /**
   * create project
   * @param {String} spaceId
   * @param {Project} params
   *  project.name {String}
   *  project.description {String}
   *  project.photo_id {String}
   */
  async create(spaceId, params) {
    return this.api.post(`/spaces/${spaceId}/trains`, params);
  }

  /**
   * get project detail
   * @param {String} spaceId
   * @param {String} projectName
   */
  async get(spaceId, projectId) {
    return this.api.get(`/spaces/${spaceId}/trains/${projectId}`);
  }

  /**
   * update project detail
   * @param {String} spaceId
   * @param {String} projectName
   * @param {Project} project
   *  project.name {String}
   *  project.description {String}
   *  project.photo_id {String}
   */
  async update(spaceId, projectId, project) {
    return this.api.patch(`/spaces/${spaceId}/trains/${projectId}`, project);
  }

  /**
   * delete project detail
   * @param {String} spaceId
   * @param {String} projectName
   */
  async delete(spaceId, projectName) {
    return this.api.delete(`/spaces/${spaceId}/trains/${projectName}`);
  }

  /**
   * get list of datasets
   * @param {String} spaceId
   */
  async getDatasetlist(spaceId) {
    return this.api.get(`/spaces/${spaceId}/datasets/list`);
  }

  /**
   * get versions of datasets
   * @param {String} spaceId
   */
  async getDatasetVersionlist(spaceId, params) {
    return this.api.get(`/spaces/${spaceId}/datasets/version/list`, params);
  }

  /**
   * 算法开发列表
   * @param {String} spaceId
   */
  async getAlgorithmlist(spaceId) {
    return this.api.get(`/spaces/${spaceId}/algorithm_development/all`);
  }

  /**
   * 算法开发版本列表
   * @param {String} spaceId
   */
  async getAlgorithmVersionlist(spaceId, algorithmId) {
    return this.api.get(`/spaces/${spaceId}/algorithm_development/${algorithmId}/version/all`);
  }

  /**
   * 训练任务配置
   * @param {String} spaceId
   */
  async trainsSetting(spaceId, trainId, params) {
    return this.api.post(`/spaces/${spaceId}/trains/${trainId}/config`, params);
  }

  /**
   * 训练任务终止
   * @param {String} spaceId
   */
  async stopTrains(spaceId, trainId) {
    return this.api.delete(`/spaces/${spaceId}/train/${trainId}`);
  }

  /**
   * 训练任务取消排队
   * @param {String} spaceId
   */
  async cancelTrains(spaceId, trainId) {
    return this.api.delete(`/spaces/${spaceId}/trains/${trainId}/cancel`);
  }

  /**
   * 首页「正在运行任务数 / 任务总数」接口
   * @param {String} spaceId
   */
  async getTaskCount() {
    return this.api.get(`/spaces/monitor/task`);
  }


  // 获取gpu使用/总数
  async getGpuUseTotalCount() {
    return this.api.get(`/spaces/monitor/gpu`);
  }
}

export default new ProjectService();
