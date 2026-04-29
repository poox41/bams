/*
 * @Description: 模型仓库
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-26 11:55:57
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-27 10:52:13
 */
import APIService from './api';

class ModelRepository {
  constructor() {
    this.api = APIService;
  }

  /**
   * 创建模型
   * @param {String} spaceId
   * @param {String} params
   */
  async createModel(spaceId, params) {
    return this.api.post(`/spaces/${spaceId}/model_repo`, params);
  }

  /**
   * 获取模型列表
   * @param {String} spaceId
   * @param {String} params
   */
  async getModelList(spaceId, params) {
    return this.api.get(`/spaces/${spaceId}/model_repo`, params);
  }

  /**
   * 删除模型
   * @param {String} spaceId
   * @param {String} repoId
   */
  async deleteModel(spaceId, repoId) {
    return this.api.delete(`/spaces/${spaceId}/model_repo/${repoId}`);
  }

  /**
   * 修改模型
   * @param {String} spaceId
   * @param {String} repoId
   */
  async editModel(spaceId, repoId, params) {
    return this.api.put(`/spaces/${spaceId}/model_repo/${repoId}`, params);
  }

  /**
   * 获取模型详情
   * @param {String} spaceId
   */
  async getModelDetail(spaceId, repoId) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${repoId}`);
  }


  /**
   * 获取模型版本列表
   * @param {String} spaceId
   * @param {String} params
   * @param {String} repoId
   */
  async getVersionlList(spaceId, params, repoId) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${repoId}/version`, params);
  }

  /**
   * 获取模型网络类型
   * @param {String} spaceId
   */
  async getModelNetList(spaceId, params) {
    return this.api.get(`/spaces/${spaceId}/model_repo/model_net`, params);
  }

  /**
   * 获取AI框架
   * @param {String} spaceId
   */
  async getAiList() {
    return this.api.get(`/ai_framework`);
  }

  /**
   * 创建模型版本
   * @param {String} spaceId
   * @param {String} params
   * @param {String} repoId
   */
  async createVersion(spaceId, params, repoId) {
    return this.api.post(`/spaces/${spaceId}/model_repo/${repoId}/version`, params);
  }

  /**
   * 编辑模型版本
   * @param {String} spaceId
   * @param {String} params
   * @param {String} repoId
   */
  async editVersion(spaceId, repoId, versionId, params) {
    return this.api.put(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}`, params);
  }

  /**
   * 删除模型版本
   * @param {String} spaceId
   * @param {String} repoId
   * @param {String} versionId
   */
  async deleteVersion(spaceId, repoId, versionId) {
    return this.api.delete(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}`);
  }

  /**
   * 获取模型版本详情
   * @param {String} spaceId
   * @param {String} repoId
   * @param {String} versionId
   */
  async getVersionDetails(spaceId, repoId, versionId) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}`);
  }

  /**
   * 详情-重新上传
   * @param {String} spaceId
   * @param {String} repoId
   * @param {String} versionId
   */
  async reloadFile(spaceId, repoId, versionId, data) {
    return this.api.post(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}/reupload`, data);
  }

  /**
   * 搜索模型文件记录
   * @param {String} spaceId
   */
  async getFilePath(spaceId, params) {
    return this.api.get(`/spaces/${spaceId}/model_repo/search_file`, params);
  }

  /**
   * 模型仓库导入
   * @param {String} spaceId
   */
  async getTrainsList(spaceId) {
    return this.api.get(`/spaces/${spaceId}/trains/all`);
  }

  /**
   * 文件上传
   * @param {String} name
   */
  async fileUpload(name, file, config) {
    return this.api.post(`/blobs/stream/upload?file_name=${name}`, file, config);
  }

  /**
   * 模型推理任务详情
   * @param {String} name
   */
  async getPredictDetail(spaceId, repoId, versionId, predictId) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}/predict/${predictId}`);
  }

  /**
   * 创建模型推理任务
   * @param {String} name
   */
  async createPredictTask(spaceId, repoId, versionId, params) {
    return this.api.post(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}/predict`, params);
  }

  /**
   * 模型推理任务 重启｜取消排队｜终止 restart | cancel | stop
   * @param {String} name
   */
  async operatePredict(spaceId, repoId, versionId, predictId, command) {
    return this.api.put(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}/predict/${predictId}/${command}`);
  }

  /**
   * 删除模型推理任务
   * @param {String} name
   */
  async deletePredict(spaceId, repoId, versionId, predictId) {
    return this.api.delete(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}/predict/${predictId}`);
  }

  /**
   * tif图片转jpg
   * @param {String} spaceId
   */
  async tifToJpg(spaceId, param) {
    return this.api.post(`/spaces/${spaceId}/tif2jpg`, param);
  }

  async getModelV2(spaceId, param) {
    return this.api.get(`/spaces/${spaceId}/model_repo/v2`, param);
  }

  async getModelVersionV2(spaceId, params, repoId) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${repoId}/version/v2`, params);
  }

  /**
   * 离线模型配置文件
   * @param {String} spaceId
   */
  async getDownloadFilePath(spaceId, repoId, versionId) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}/model.json`);
  }

  /**
   * 推理日志
   * @param {String} spaceId
   */
  async getPredictLog(spaceId, repoId, versionId, predictId) {
    return this.api.get(`/spaces/${spaceId}/model_repo/${repoId}/version/${versionId}/predict/${predictId}/log`);
  }
}

export default new ModelRepository();
