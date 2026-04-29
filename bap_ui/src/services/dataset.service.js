/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-24 14:43:20
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-01-05 13:59:13
 */
import APIService from './api';

class DatasetService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of datasets
   * @param {String} spaceId
   */
  async list({ spaceId, ...args }) {
    return this.api.get(`/spaces/${spaceId}/datasets`, { ...args, search_mode: 'like' });
  }

   /**
   * get list of datasets-version
   * @param {String} spaceId
   * @param {String} name
   */
    async versionList({ spaceId, ...args }) {
      return this.api.get(`/spaces/${spaceId}/datasets/version`, { ...args });
    }

  /**
   * create dataset
   * @param {String} spaceId
   * @param {Dataset} dataset
   *  dataset.name {String}
   *  dataset.description {String}
   *  dataset.dataType {String}
   *  dataset.importMethod {String}
   *  dataset.filePath {String}
   */
  async create(spaceId, dataset) {
    return this.api.post(`/spaces/${spaceId}/datasets`, dataset);
  }

  /**
   * update dataset info
   * @param {String} spaceId
   * @param {String} datasetId
   * @param {Dataset} dataset
   *  dataset.name {String}
   *  dataset.description {String}
   *  dataset.dataType {String}
   *  dataset.importMethod {String}
   *  dataset.filePath {String}
   */
  async update(spaceId, datasetId, dataset) {
    return this.api.patch(`/spaces/${spaceId}/datasets/${datasetId}`, dataset);
  }

  /**
   * delete dataset
   * @param {String} spaceId
   * @param {String} name
   */
  async delete(spaceId, name) {
    return this.api.delete(`/spaces/${spaceId}/datasets`, { name });
  }

  /**
   * delete dataset version
   * @param {String} spaceId
   * @param {String} datasetId
   */
   async deleteVersion(spaceId, datasetId) {
    return this.api.delete(`/spaces/${spaceId}/datasets/${datasetId}`);
  }

  /**
   * list server addresses
   * @param {String} spaceId
   */
  async listAddress(spaceId) {
    return this.api.get(`/spaces/${spaceId}/dataset_address`);
  }

  /**
   * getDir
   * @param {String} spaceId
   */
   async getDir(spaceId) {
    return this.api.get(`/spaces/${spaceId}/blobs/dir`);
  }

  /**
   * getdetail
   * @param {String} spaceId
   * @param {String} dataset_id
   */
   async getDetail(spaceId, dataset_id) {
    return this.api.get(`/spaces/${spaceId}/datasets/${dataset_id}`);
  }

  /**
   * download
   * @param {String} spaceId
   * @param {String} dataset_id
   */
   async download(spaceId, dataset_id) {
    return this.api.get(`/spaces/${spaceId}/datasets/download/${dataset_id}`);
  }
}

export default new DatasetService();
