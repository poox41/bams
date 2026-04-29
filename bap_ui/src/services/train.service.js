import APIService from './api';

class TrainService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of trains
   * @param {String} spaceId
   * @param {String} projectId
   */
  async list(spaceId, projectId) {
    return this.api.get(`/spaces/${spaceId}/projects/${projectId}/trains`);
  }

  /**
   * 获取某个训练详情
   * @param {String} trainId
   * @param {String} projectId
   * @param {String} spaceId
   */
  async get(spaceId, trainId) {
    return this.api.get(`/spaces/${spaceId}/trains/${trainId}`);
  }

  /**
   * create train
   * @param {String} spaceId
   * @param {String} projectId
   * @param {Object} train
   *  train.name {String}
   *  train.dataset_id {String}
   *  train.algorithm_id {String}
   *  train.algorithm_version_id {String}
   *  train.dataset_file_path {String}
   *  train.output_result_path {String}
   *  train.run_command {String}
   *  train.action {String} (action:save/run)
   *  train.container_configuration {String}
   *  train.container_number {String}
   *  train.framework_id {String}
   */
  async create(spaceId, projectId, train) {
    return this.api.post(`/spaces/${spaceId}/projects/${projectId}/trains`, train);
  }

  /**
   * 删除训练
   * @param {String} spaceId
   * @param {String} projectId
   * @param {String} trainId
   */
  async delete(spaceId, projectId, trainId) {
    return this.api.delete(`/spaces/${spaceId}/projects/${projectId}/trains/${trainId}`);
  }

  /**
   * 更新训练状态
   * @param {String} spaceId
   * @param {String} projectId
   * @param {String} trainId
   * @param {String} action
   */
  async update(spaceId, projectId, trainId, action) {
    return this.api.patch(`/spaces/${spaceId}/projects/${projectId}/trains/${trainId}`, action);
  }

  /**
   * 获取训练容器列表
   * @param {String} spaceId
   * @param {String} projectId
   * @param {String} trainId
   */
  async getLogList(spaceId, trainId) {
    return this.api.get(`/spaces/${spaceId}/trains/${trainId}/containers`);
  }

  /**
   * 获取某个容器的训练日志
   * @param {String} spaceId
   * @param {String} trainId
   * @param {String} podName
   * @param {String} containerName
   */
  async getLogContent(spaceId, trainId, podName, containerName) {
    return this.api.get(`/spaces/${spaceId}/trains/${trainId}/${podName}/${containerName}/logs`);
  }

  /**
   * 获取训练结果
   * @param {String} spaceId
   * @param {String} projectId
   * @param {String} trainId
   */
  async getResult(spaceId, projectId, trainId) {
    return this.api.get(`/spaces/${spaceId}/projects/${projectId}/trains/${trainId}/train_results`);
  }

  /**
   * 发布模型
   * @param {String} spaceId
   * @param {String} projectId
   * @param {String} trainId
   * @param {String} releasePath
   */
  async releaseModel(spaceId, projectId, trainId, releasePath) {
    return this.api.post(`/spaces/${spaceId}/projects/${projectId}/trains/${trainId}/train_model`, releasePath);
  }

  /**
   * 获取优先级列表
   * @param {String} spaceId
   */
  async getPriority(spaceId) {
    // /spaces/{space_id}/train/priority
    return this.api.get(`/spaces/${spaceId}/train/priority`);
  }

}

export default new TrainService();
