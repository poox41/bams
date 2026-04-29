/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-03-17 10:41:59
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-17 10:43:00
 */
import APIService from './api';

class AuditLogService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of userName
   * @param {String} spaceId
   */
  async list(spaceId, data) {
    return this.api.get(`/spaces/${spaceId}/audit_log`, data);
  }
}

export default new AuditLogService();
