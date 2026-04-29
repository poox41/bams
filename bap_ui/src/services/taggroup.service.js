/*
 * @Author: your name
 * @Date: 2021-12-29 15:34:09
 * @LastEditTime: 2022-01-13 15:19:01
 * @LastEditors: jingxinhang
 * @Description: 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 * @FilePath: \dap_ui\src\services\taggroup.service.js
 */
import APIService from './api';

class TagGroupService {
    constructor() {
        this.api = APIService;
    }

    // get list of taggroup
    async list({ space_id, ...args }) {
        return this.api.get(`/spaces/${space_id}/taggroup`, { ...args });
    }

    // create taggroup
    async create(spaceId, taggroup) {
        return this.api.post(`/spaces/${spaceId}/taggroup`, taggroup);
    }

    // delete taggroup
    async delete(spaceId, taggroupId) {
        return this.api.delete(`/spaces/${spaceId}/taggroup/${taggroupId}`);
    }

    // get tag
    async listDetail({ space_id, id, ...args }) {
        return this.api.get(`/spaces/${space_id}/taglabel/${id}`, { ...args });
    }

    // create tag
    async createDetail(spaceId, name, taggroupId) {
        return this.api.post(`/spaces/${spaceId}/taglabel`, { tag_group_id: taggroupId, label_name: name });
    }

    // update tag
    async update(spaceId, tagId, tagName, taggroupId) {
        return this.api.patch(`/spaces/${spaceId}/taglabel/${tagId}`, { tag_group_id: taggroupId, label_name: tagName });
    }

    // delete tag
    async deleteDetail(spaceId, tagId) {
        return this.api.delete(`/spaces/${spaceId}/taglabel/${tagId}`);
    }
}

export default new TagGroupService();
