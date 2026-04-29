/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-24 14:43:20
 * @LastEditors: Tentel
 * @LastEditTime: 2022-09-26 17:56:28
 */
import APIService from './api';

class WorkSpaceService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of dataspace
   * @param {String} space_id
   */
  async list({ space_id, ...args }) {
    return this.api.get(`/spaces/${space_id}/dataspace`, { ...args, search_mode: 'like' });
  }

  /**
   * create dataspace
   * @param {String} spaceId
   * @param {Dataset} dataspace
   */
   async create(spaceId, dataspace) {
    return this.api.post(`/spaces/${spaceId}/dataspace`, dataspace);
  }

  /**
   * delete dataspace
   * @param {String} spaceId
   * @param {String} dataspace_id
   */
   async delete(spaceId, dataspace_id) {
    return this.api.delete(`/spaces/${spaceId}/dataspace/${dataspace_id}`);
  }

  /**
   * 创建标注任务
   * @param {String} spaceId
   * @param {String} workspaceId
   */
  async createAnnotation(spaceId, param) {
    return this.api.post(`/spaces/${spaceId}/annotation_task/task`, param);
  }

  /**
   * 获取工作区详情
   * @param {String} spaceId
   * @param {String} workspaceId
   */
  async getWorkspaceDetail(spaceId, workspaceId) {
    return this.api.get(`/spaces/${spaceId}/dataspace/${workspaceId}`);
  }

  /**
   * 获取标注任务列表-工作台入口
   * @param {String} spaceId
   * @param {String} workspaceId
   */
  async getAnnotationlist(spaceId, workspaceId) {
    return this.api.get(`/spaces/${spaceId}/annotation_task/workspace/${workspaceId}`);
  }

  /**
   * 获取标注详情-工作台入口
   * @param {String} spaceId
   * @param {String} annotationId
   */
  async getAnnotationDetail(spaceId, annotationId) {
    return this.api.get(`/spaces/${spaceId}/annotation_task/detail/${annotationId}`);
  }

  /**
   * 删除标注任务
   * @param {String} spaceId
   * @param {String} annotationId
   */
  async deleteAnnotationTask(spaceId, annotationId) {
    return this.api.delete(`/spaces/${spaceId}/annotation_task/task/${annotationId}`);
  }

  /**
   * 发布数据集
   * @param {String} spaceId
   * @param {String} annotationId
   * @param {String} params
   */
  async publishDataset(spaceId, annotationId, params) {
    return this.api.post(`/spaces/${spaceId}/annotation_task/dataset/${annotationId}`, params);
  }

  /**
   * 导入标签组
   * @param {String} spaceId
   * @param {String} annotationId
   * @param {String} params
   */
  async importTagGroup(spaceId, annotationId, params) {
    return this.api.patch(`/spaces/${spaceId}/annotation_task/task/label/${annotationId}`, params);
  }

  /**
   * 获取协作人员列表
   * @param {String} spaceId
   */
  async getWorkersList(spaceId) {
    return this.api.get(`/spaces/${spaceId}/users`);
  }

  /**
   * 获取标注任务图片列表
   * @param {String} spaceId
   * @param {String} annotationId
   */
  async getAnnotationImageList(spaceId, annotationId, params) {
    return this.api.get(`/spaces/${spaceId}/annotation_file/${annotationId}`, params);
  }

  /**
   * 获取工作台任务图片列表
   * @param {String} spaceId
   * @param {String} annotationId
   */
  async getWorkspaceImageList(spaceId, workspaceId, params) {
    return this.api.get(`/spaces/${spaceId}/dataspace/${workspaceId}/files`, params);
  }

  /**
   * 获取工作台-工具栏接口
   * @param {String} spaceId
   * @param {String} workspaceId
   * @param {String} taskType
   */
  async getWorkspaceTools(spaceId, workspaceId, taskType) {
    return this.api.get(`/spaces/${spaceId}/dataspace/${workspaceId}/toolbar/${taskType}`);
  }

  /**
   * 同步工作台
   * @param {String} spaceId
   * @param {String} workspaceId
   * @param {String} params
   */
  async syncWorkspace(spaceId, annotationId, params) {
    return this.api.post(`/spaces/${spaceId}/annotation_task/workspace/${annotationId}`, params);
  }

  /**
   * 获取组件平台地址
   */
  async getComponentAdress() {
    return this.api.get(`/micro`, { service_type: 'father' });
  }

  /**
   * 获取标签组列表
   */
  async getTagslist({ space_id, ...args }) {
    return this.api.get(`/spaces/${space_id}/annotation_task/taggroup`, { ...args });
  }

  /**
   * 获取数据集名称列表
   */
  async getDatasetlist({ spaceId }) {
    return this.api.get(`/spaces/${spaceId}/annotation_task/datasets`);
  }

  /**
   * 批量删除文件
   * @param {String} spaceId
   * @param {String} workspaceId
   * @param {String} params
   */
  async deleteWorkspaceImage(spaceId, workspaceId, params) {
    return this.api.post(`/spaces/${spaceId}/dataspace/${workspaceId}/multi_delete`, params);
  }

  /**
   * 测试api
   * @param {String} api
   */
  async testApi(api) {
    return this.api.get(`/spaces/api/forwarding?redirect=${api}`);
  }
}

export default new WorkSpaceService();
