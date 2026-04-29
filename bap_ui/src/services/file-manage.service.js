import APIService from './api';

class FileManageService {
  constructor() {
    this.api = APIService;
  }

  /**
   * 获取租户的文件列表
   * @param {String} spaceId
   */
  async getFileUrl(spaceId) {
    return this.api.get(`/spaces/${spaceId}/file_manager`);
  }
}

export default new FileManageService();
