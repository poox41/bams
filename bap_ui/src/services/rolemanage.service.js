/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-15 16:02:41
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-16 17:42:23
 */


import APIService from './api';

class RoleService {
    constructor() {
        this.api = APIService;
    }

    // get permission tree
    async getPermission() {
      return this.api.get(`/permissions`);
    }

    // get list of role
    async list({ ...args }) {
        return this.api.get(`/role`, { ...args });
    }

    // get detail of role
    async getRoleDetail(id) {
      return this.api.get(`/role/${id}`);
    }

    // create role
    async create(role) {
        return this.api.post(`/role`, role);
    }

    // update role
    async update(role, id) {
      return this.api.put(`/role/${id}`, role);
  }

    // delete taggroup
    async delete(id) {
        return this.api.delete(`/role/${id}`);
    }

}

export default new RoleService();
