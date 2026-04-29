import APIService from './api';

class CostService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of userName
   * @param {String} spaceId
   */
  async list(spaceId) {
    return this.api.get(`/spaces/${spaceId}/assess`);
  }

  /**
   * get pdf download url
   * @param {String} spaceId
   */
  async getPdfUrl(spaceId) {
    return this.api.get(`/spaces/${spaceId}/assess/pdf`);
  }

  /**
   * get excel download url
   * @param {String} spaceId
   */
  async getExcelUrl(spaceId) {
    return this.api.get(`/spaces/${spaceId}/assess/excel`);
  }
}

export default new CostService();
