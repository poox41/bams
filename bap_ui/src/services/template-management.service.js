/*
 * @Description: 资源规格管理
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-14 10:08:58
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-26 16:41:44
 */
import APIService from './api';

class TemplateManagement {
  constructor() {
    this.api = APIService;
  }

  /**
   * 新增配额管理
   * @param {String} spaceId
   * @param {String} params
   */
  async create(space_id, params) {
    return this.api.post(`/spaces/${space_id}/templates`, params);
  }

  /**
   * 获取配额管理列表
   * @param {String} params
   */
  async getList(space_id, params) {
    return this.api.get(`/spaces/${space_id}/templates`, params);
  }

  /**
   * 修改配额管理
   * @param {String} params
   */
  async edit(space_id, template_id, params) {
    return this.api.put(`/spaces/${space_id}/templates/${template_id}`, params);
  }

  /**
   * 获取配额管理详情
   * @param {String} specID
   */
  async getDetail(space_id, template_id) {
    return this.api.get(`/spaces/${space_id}/templates/${template_id}`);
  }

  async manage(space_id, template_id, data) {
    return this.api.patch(`/spaces/${space_id}/templates/${template_id}/manage`, data);
  }

  async delTemplate(space_id, template_id) {
    return this.api.delete(`/spaces/${space_id}/templates/${template_id}`);
  }

  async getMenu(type) {
    return this.api.get(`/category?code=KSH0001&type=${type}`);
  }

  async preview(space_id, file_id) {
    return this.api.get(`/spaces/${space_id}/components_admin/check/${file_id}`);
  }
}

export default new TemplateManagement();
