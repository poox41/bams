/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-24 14:43:20
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-29 10:16:50
 */
import APIService from './api';

class MemberManageService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of userName
   */
   async allRole(username) {
    // http://192.168.101.7:30447/v1/users
    return this.api.get(`/users/all?username=${username}`);
  }

  /**
   * get list of dataspace
   * @param {String} space_id
   */
  async list({ space_id, ...args }) {
    return this.api.get(`/space/${space_id}/users`, { ...args });
  }

  /**
   * get list of role
   */
   async getRoleList() {
    return this.api.get(`/role/all`);
  }

  /**
   * edit member
   * @param {String} spaceId
   * @param {String} userId
   */
   async edit({ spaceId, userId, id }) {
    return this.api.put(`/spaces/${spaceId}/users/${userId}/role`, { space_role_id: id });
  }

  /**
   * create member
   * @param {String} spaceId
   * @param {String} userId
   */
   async createData({ spaceId, userId, id }) {
    return this.api.post(`/spaces/${spaceId}/users/${userId}/role`, { space_role_id: id });
  }

  /**
   * del space's member
   * @param {String} spaceId
   * @param {String} userId
   */
   async delMember(spaceId, userId) {
    return this.api.delete(`/spaces/${spaceId}/users/${userId}`);
  }
}

export default new MemberManageService();
