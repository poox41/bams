/*
 * @Description: 模型压缩
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-25 10:33:46
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-08 13:45:30
 */
import APIService from './api';

class ModelCompression {
  constructor() {
    this.api = APIService;
  }

  /**
   * 创建压缩任务
   * @param {String} spaceId
   * @param {String} params
   */
  async createCompression(spaceId, params) {
    return this.api.post(`/spaces/${spaceId}/model_compress`, params);
  }

  /**
   * 获取压缩任务列表
   * @param {String} spaceId
   * @param {String} params
   */
  async getList(spaceId, params) {
    return this.api.get(`/spaces/${spaceId}/model_compress`, params);
  }

  /**
   * 获取压缩任务列表-all
   * @param {String} spaceId
   * @param {String} params
   */
  async getListAll(spaceId) {
    return this.api.get(`/spaces/${spaceId}/model_repo/all`);
  }

  /**
    * 删除压缩任务
    * @param {String} spaceId
    * @param {String} params
    */
  async deleteModelRepo(spaceId, modelCompressId) {
    return this.api.delete(`/spaces/${spaceId}/model_compress/${modelCompressId}`);
  }

  /**
    * 获取压缩任务详情
    * @param {String} spaceId
    * @param {String} params
    */
  async getModelDetail(spaceId, modelCompressId) {
    return this.api.get(`/spaces/${spaceId}/model_compress/${modelCompressId}/detail`);
  }

  /**
    * 获取压缩版本
    * @param {String} spaceId
    * @param {String} params
    */
  async getModelVersionList(spaceId, modelCompressId, params) {
    return this.api.get(`/spaces/${spaceId}/model_compress/${modelCompressId}/version`, params);
  }

  /**
    * 模型原始版本列表-all
    * @param {String} spaceId
    * @param {String} params
    */
  async getAllVersionList(spaceId, modelCompressId) {
    return this.api.get(`/spaces/${spaceId}/model_compress/${modelCompressId}/version/all?status=success`);
  }

  /**
    * 创建模型压缩版本
    * @param {String} spaceId
    * @param {String} params
    */
  async createModelVersion(spaceId, modelCompressId, params) {
    return this.api.post(`/spaces/${spaceId}/model_compress/${modelCompressId}/version`, params);
  }

  /**
    * 获取模型配置文件
    * @param {String} spaceId
    * @param {String} podName
    */
  async getModelConfig() {
    return this.api.get(`settings/all?config_type=MODEL_CONFIG`);
  }

  /**
    * 删除模型压缩版本
    * @param {String} spaceId
    * @param {String} params
    */
  async deleteModelVersion(spaceId, modelCompressId, version) {
    return this.api.delete(`/spaces/${spaceId}/model_compress/${modelCompressId}/version/${version}`);
  }

  /**
    * 修改模型压缩版本任务状态
    * @param {String} spaceId
    * @param {String} params
    */
  async editModelStatus(spaceId, modelCompressId, params) {
    return this.api.put(`/spaces/${spaceId}/model_repo/${modelCompressId}/compress/version/1.0`, params);
  }

  /**
    * 获取模型压缩版本任务详情
    * @param {String} spaceId
    * @param {String} params
    */
  async getModelVersionDetail(spaceId, modelCompressId, version) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${modelCompressId}/compress/version/${version}`);
  }

  /**
    * 获取压缩任务的pod列表
    * @param {String} spaceId
    * @param {String} modelCompressId
    */
  async getModelVersionPods(spaceId, modelCompressId, version) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${modelCompressId}/compress/version/${version}/pods`);
  }

  /**
    * 获取压缩任务的pod下容器日志
    * @param {String} spaceId
    * @param {String} podName
    */
  async getModelVersionPodLogs(spaceId, podName, containerName) {
    return this.api.get(`/spaces/${spaceId}/pod/${podName}/container/${containerName}`);
  }

  /**
    * 获取压缩任务的p8s监控数据
    * @param {String} spaceId
    * @param {String} podName
    */
  async getModelVersionMonitor(spaceId, modelCompressId, version, params) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${modelCompressId}/compress/version/${version}/monitor`, params);
  }

  /**
    * 获取压缩任务的结果数据
    * @param {String} spaceId
    * @param {String} podName
    */
  async getModelVersionResultPath(spaceId, modelCompressId, version) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${modelCompressId}/compress/version/${version}/result_path`);
  }

  /**
    * 创建工作台
    * @param {String} spaceId
    * @param {String} podName
    */
  async createWorkbench(spaceId, modelCompressId, params) {
    return this.api.post(`/spaces/${spaceId}/model_compress/${modelCompressId}/workbench`, params);
  }

  /**
    * 获取工作台详情
    * @param {String} spaceId
    * @param {String} podName
    */
  async getWorkbenchStatus(spaceId, modelCompressId) {
    return this.api.get(`/spaces/${spaceId}/model_compress/${modelCompressId}/workbench`);
  }

  /**
    * 更新工作台状态
    * @param {String} spaceId
    * @param {String} podName
    */
  async updateWorkbenchStatus(spaceId, modelCompressId, workbenchId, params) {
    return this.api.patch(`/spaces/${spaceId}/model_compress/${modelCompressId}/workbench/${workbenchId}`, params);
  }

  /**
    * 更新工作台状态
    * @param {String} spaceId
    * @param {String} podName
    */
  async closeWorkbench(spaceId, modelCompressId, workbenchId) {
    return this.api.delete(`/spaces/${spaceId}/model_compress/${modelCompressId}/workbench/${workbenchId}`);
  }

  /**
    * 更新工作台资源
    * @param {String} spaceId
    * @param {String} podName
    */
  async updateWorkbenchResource(spaceId, modelCompressId, params) {
    return this.api.patch(`/spaces/${spaceId}/model_repo/${modelCompressId}/workbench/resource`, params);
  }

  /**
  * 压缩版本取消排队
  * @param {String} spaceId
  * @param {String} podName
  */
  async cancelModelCompression(spaceId, modelCompressId, versionId) {
    return this.api.delete(`/spaces/${spaceId}/model_compress/${modelCompressId}/version/${versionId}/cancel`);
  }

  /**
  * 压缩版本终止
  * @param {String} spaceId
  * @param {String} podName
  */
  async stopModelCompression(spaceId, modelCompressId, versionId) {
    return this.api.delete(`/spaces/${spaceId}/model_compress/${modelCompressId}/version/${versionId}/termination`);
  }

  /**
  * 获取压缩版本详情
  * @param {String} spaceId
  * @param {String} podName
  */
  async getCompressionDetail(spaceId, modelCompressId, versionId) {
    return this.api.get(`/spaces/${spaceId}/model_compress/${modelCompressId}/version/${versionId}`);
  }

  /**
   * 获取训练容器列表
   * @param {String} spaceId
   * @param {String} versionId
   * @param {String} modelCompressId
   */
  async getLogList(spaceId, modelCompressId, versionId) {
    return this.api.get(`/spaces/${spaceId}/model_compress/${modelCompressId}/version/${versionId}/pods`);
  }

  /**
   * 获取某个容器的训练日志
   * @param {String} spaceId
   * @param {String} modelCompressId
   * @param {String} podName
   */
  async getLogContent(spaceId, modelCompressId, versionId, podName, containerName) {
    return this.api.get(`/spaces/${spaceId}/model_compress/${modelCompressId}/version/${versionId}/${podName}/${containerName}/logs`);
  }

  /**
   * 模型归档
   * @param {String} spaceId
   * @param {String} modelCompressId
   * @param {String} versionId
   * @param {String} params
   */
  async modelArchive(spaceId, modelCompressId, versionId, params) {
    return this.api.post(`/spaces/${spaceId}/model_compress/${modelCompressId}/version/${versionId}/archive`, params);
  }

  /**
   * 获取执行结果文件
   * @param {String} spaceId
   * @param {String} modelCompressId
   * @param {String} versionId
   * @param {String} params
   */
  async getResult(spaceId, modelCompressId, params) {
    return this.api.post(`/spaces/${spaceId}/model_compress/${modelCompressId}/result`, params);
  }

  /**
   * 详情-获取模型结果下载文件
   * @param {String} spaceId
   * @param {String} modelCompressId
   * @param {String} versionId
   * @param {String} params
   */
  async getFileResult(spaceId, modelCompressId, versionId) {
    return this.api.get(`/spaces/${spaceId}/model_compress/${modelCompressId}/version/${versionId}/result_path`);
  }

}

export default new ModelCompression();
