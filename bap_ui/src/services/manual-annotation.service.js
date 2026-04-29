import APIService from './api';

class ManualAnnotationService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of manual annotation
   * @param {String} spaceId
   */
  async list(spaceId) {
    return this.api.get(`/spaces/${spaceId}/annotation_task/manual`);
  }

  /**
   * create manual annotation
   * @param {String} spaceId
   * @param {annotation} annotation
   *  annotation.name {String}
   *  annotation.destination_path {String}
   *  annotation.source_path {String}
   */
  async create(spaceId, annotation) {
    return this.api.post(`/spaces/${spaceId}/annotation_task/manual`, annotation);
  }

  /**
   * delete manual annotation
   * @param {String} spaceId
   * @param {String} annotationId
   */
  async delete(spaceId, annotationId) {
    return this.api.delete(`/spaces/${spaceId}/annotation_task/manual/${annotationId}`);
  }

  /**
   * get manual annotation detail
   * @param {String} spaceId
   * @param {String} annotationId
   */
  async get(spaceId, annotationId) {
    return this.api.get(`/spaces/${spaceId}/annotation_task/manual/${annotationId}`);
  }

  /**
   * revise annotation
   * @param {String} spaceId
   * @param {String} annotationId
   * @param {String} name
   */
  async revise(spaceId, annotationId, name) {
    return this.api.patch(`/spaces/${spaceId}/annotation_task/manual/${annotationId}`, name);
  }

  /**
   * save annotation picture
   * @param {String} spaceId
   * @param {String} annotationId
   * @param {annotationInfo} annotationInfo
   *  annotationInfo.image_height {String}
   *  annotationInfo.image_width {String}
   *  annotationInfo.image_path {String}
   *  annotationInfo.index {String}
   *  annotationInfo.line_color {String}
   *  annotationInfo.shapes {shapes}
   *    annotationInfo.shapes.label {String}
   *    annotationInfo.shapes.points {String}
   *    annotationInfo.shapes.shape_type {String}
   */
  async save(spaceId, annotationId, annotationInfo) {
    return this.api.post(`/spaces/${spaceId}/annotation_task/manual/${annotationId}`, annotationInfo);
  }

  /**
   * recognition Content
   * @param {String} spaceId
   * @param {String} annotationId
   * @param {Object} annotationInfo
   */
  async recognition(spaceId, annotationId, annotationInfo) {
    // http://192.168.130.21:8081/v1/spaces/{space_id}/annotation_task/manual/{annotation_task_id}/reasoning
    return this.api.post(`/spaces/${spaceId}/annotation_task/manual/${annotationId}/reasoning`, annotationInfo);
  }

  /**
   * get image
   * @param {String} spaceId
   * @param {String} annotationId
   * @param {String} pictureIndex
   */
  async getImg(spaceId, annotationId, pictureIndex) {
    return this.api.get(`/spaces/${spaceId}/annotation_task/manual/${annotationId}/${pictureIndex}`);
  }

  /**
   * 收藏图片
   * @param {String} spaceId
   * @param {String} annotationId
   * @param {String} pictureIndex
   * @param {object} data
   * data.collected {True & False}
   */
  async collect(spaceId, annotationId, pictureIndex, data) {
    // http://192.168.101.6:30447/v1/spaces/{space_id}/annotation_task/manual/{annotation_task_id}/{picture_index}
    return this.api.patch(`/spaces/${spaceId}/annotation_task/manual/${annotationId}/${pictureIndex}`, data);
  }

  /**
   * 数据标注-缩略图列表
   * @param {String} spaceId
   * @param {String} annotationId
   * @param {object} params
   */
  async getThumbnailList(spaceId, annotationId, params) {
    return this.api.get(`/spaces/${spaceId}/annotation_pictures/${annotationId}`, params);
  }

  /**
   * 数据标注-任务标签列表
   * @param {String} spaceId
   * @param {String} annotationId
   */
  async getTaskTagsList(spaceId, annotationId) {
    return this.api.get(`/spaces/${spaceId}/annotation_tags_list/task/${annotationId}`);
  }

  /**
   * 数据标注-添加标签
   * @param {String} spaceId
   * @param {String} annotationId
   */
  async createTag(spaceId, params) {
    return this.api.post(`/spaces/${spaceId}/annotation_tags`, params);
  }

  /**
   * 数据标注-删除标签
   * @param {String} spaceId
   * @param {String} params
   */
  async deleteTag(spaceId, annotationId, params) {
    return this.api.delete(`/spaces/${spaceId}/annotation_tags/${annotationId}`, params);
  }

  /**
   * 数据标注-获取图片标注详情
   * @param {String} spaceId
   * @param {String} params
   */
  async getPicAnnotation(spaceId, annotationId, pictureId) {
    return this.api.get(`/spaces/${spaceId}/annotation_tags_list/pictsure/${annotationId}/${pictureId}`);
  }

  /**
   * get image Info
   * @param {String} spaceId
   * @param {String} annotationId
   * @param {String} pictureIndex
   */
  async getImgInfo(spaceId, annotationId, pictureIndex) {
    return this.api.get(`/spaces/${spaceId}/annotation_tags/picture/${annotationId}/${pictureIndex}`);
  }

  /**
   * save image Info
   * @param {String} spaceId
   * @param {String} params
   */
  async saveImgInfo(spaceId, params) {
    return this.api.post(`/spaces/${spaceId}/annotation_task/picture/save`, params);
  }

  /**
   * 数据标注发布数据集
   * @param {String} spaceId
   */
  async createDatasets(spaceId, annotationId, params) {
    return this.api.post(`/spaces/${spaceId}/annotation_tags/${annotationId}/dataset`, params);
  }
}

export default new ManualAnnotationService();
