/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-04-21 14:56:54
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-25 09:44:21
 */
import APIService from './api';

class NewTenantService {
  constructor() {
    this.api = APIService;
  }

  async getSpacesList(data) {
    return this.api.get('/organizations', data);
  }

  async addTenant(data) {
    return this.api.post(`/organizations`, data);
  }

  async delTenant(id) {
    return this.api.delete(`/organizations/${id}`);
  }

  async updateTenant(id, data) {
    return this.api.patch(`/organizations/${id}`, data);
  }

  async tenantDetail(id) {
    return this.api.get(`/organizations/${id}`);
  }

  async memberList(id, data) {
    return this.api.get(`/organizations/${id}/users`, data);
  }

  async spaceList(id, data) {
    return this.api.get(`/organizations/${id}/spaces`, data);
  }

  async addMember(tenantId, userId) {
    return this.api.patch(`/organizations/${tenantId}/users/${userId}`);
  }

  async delMember(tenantId, userId) {
    return this.api.delete(`/organizations/${tenantId}/users/${userId}`);
  }

  async addSpace(tenantId, data) {
    return this.api.post(`/organizations/${tenantId}/spaces`, data);
  }

  async delSpace(tenantId, spaceId) {
    return this.api.delete(`/organizations/${tenantId}/spaces/${spaceId}`);
  }


  async spaceDetail(tenantId, spaceId) {
    return this.api.get(`/organizations/${tenantId}/spaces/${spaceId}`);
  }

  async userList(tenantId, spaceId, data) {
    return this.api.get(`/organizations/${tenantId}/spaces/${spaceId}/users`, data);
  }

  async updateSpace(tenantId, spaceId, data) {
    return this.api.put(`/organizations/${tenantId}/spaces/${spaceId}`, data);
  }

  async createUser(tenantId, spaceId, userId, data) {
    return this.api.post(`/organizations/${tenantId}/spaces/${spaceId}/users/${userId}/role`, data);
  }

  async editUser(tenantId, spaceId, userId, data) {
    return this.api.put(`/organizations/${tenantId}/spaces/${spaceId}/users/${userId}/role`, data);
  }

  async delUser(tenantId, spaceId, userId) {
    return this.api.delete(`/organizations/${tenantId}/spaces/${spaceId}/users/${userId}`);
  }

  async allRole(tenantId, name) {
    return this.api.get(`/organizations/${tenantId}/users/all?name=${name}`);
  }


}

export default new NewTenantService();
