import APIService from './api';

class ManageService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of userName
   */
  async list(data) {
    // http://192.168.101.7:30447/v1/users
    return this.api.get(`/users`, data);
  }

  /**
   * add user
   * @param {Object} data
   * data.username {String}
   * data.email {String}
   * data.password {String}
   * data.platform_role {String}
   */
  async add(data) {
    // http://192.168.101.7:30447/v1/users
    return this.api.post(`/users`, data);
  }

  /**
   * update user info
   * @param {String} userId
   * @param {Object} data
   * data.is_frozen {String} 是否禁用
   * data.password {String}
   */
  async update(userId, data) {
    // http://192.168.101.7:30447/v1/users/{user_id}
    return this.api.patch(`/users/${userId}`, data);
  }

  /**
   * update user password
   * @param {String} userId
   * @param {Object} data
   * data.is_frozen {String} 是否禁用
   * data.password {String}
   */
  async updatePassword(userId, data) {
    // http://192.168.101.7:30447/v1/users/{user_id}
    return this.api.post(`/users/${userId}`, data);
  }

  /**
   * get list of space
   */
  async listSpace() {
    // http://192.168.101.7:30447/v1/spaces
    return this.api.get(`/spaces`);
  }

  /**
   * add space
   * @param {Object} data
   * data.description {String}
   * data.name {String}
   * data.organization_id {String}
   * data.short_name {String}
   */
  async addSpace(data) {
    // http://192.168.101.7:30447/v1/spaces
    return this.api.post(`/spaces`, data);
  }

  /**
   * update space
   * @param {String} spaceId
   * @param {Object} data
   * data.description {String}
   * data.name {String}
   */
  async updateSpace(spaceId, data) {
    // http://192.168.101.7:30447/v1/spaces/{space_id}
    return this.api.put(`/spaces/${spaceId}`, data);
  }

  /**
   * delete space
   * @param {String} spaceId
   */
  async deleteSpace(spaceId) {
    // http://192.168.101.7:30447/v1/spaces/{space_id}
    return this.api.delete(`/spaces/${spaceId}`);
  }

  /**
   * add space's member
   * @param {String} spaceId
   * @param {String} userId
   * @param {Object} data
   * data.space_role {String}
   */
  async addMember(spaceId, userId, data) {
    // http://192.168.101.7:30447/v1/spaces/{space_id}/users/{user_id}
    return this.api.patch(`/spaces/${spaceId}/users/${userId}`, data);
  }

  /**
   * del space's member
   * @param {String} spaceId
   * @param {String} userId
   */
  async delMember(spaceId, userId) {
    // http://192.168.101.7:30447/v1/spaces/{space_id}/users/{user_id}
    return this.api.delete(`/spaces/${spaceId}/users/${userId}`);
  }

   /**
   * get list of memberList
   */
  async memberList({ spaceId, ...args }) {
    // http://192.168.101.7:30447/v1/users
    return this.api.get(`/space/${spaceId}/users`, args);
  }

  /**
 * get info of user
 */
  async userInfo(spaceId) {
    // http://192.168.101.7:30447/v1/users
    return this.api.get(`/spaces/${spaceId}`);
  }

  async getResource() {
    // http://192.168.101.7:30447/v1/users
    return this.api.get(`/settings?config_type=PLATFORM_RESOURCES`);
  }

}

export default new ManageService();
