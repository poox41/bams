import APIService from './api';

class ImageService {
  constructor() {
    this.api = APIService;
  }

  /**
   * get list of image task
   * @param {String} spaceId
   */
  // eslint-disable-next-line class-methods-use-this
  async list(spaceId) {
    return this.api.get(`/spaces/${spaceId}/enhancement/task`);
    // console.log(spaceId);
    // return new Promise((resolve) => {
    //   const data = [
    //     {
    //         total: "3",
    //         name: "dsdas2h",
    //         source_path: "./train",
    //         status: "on",
    //         enhanced: "0",
    //         created_at: "1636896878.1409699917",
    //         updated_at: "1636896878.1416800022",
    //         destination_path: "/nfs/dap/data/goofy/dataset/train3",
    //         id: "b1a08e11-0232-4972-8c2d-7a182e871b26"
    //     }
    // ];
    //   resolve(data);
    // });
  }

  /**
   * create image task
   * @param {String} spaceId
   * @param {annotation} data
   *  data.name {String}
   *  data.destination_path {String}
   *  data.source_path {String}
   */
  async create(spaceId, data) {
    return this.api.post(`/spaces/${spaceId}/enhancement/task`, data);
  }

  /**
   * delete image
   * @param {String} spaceId
   * @param {String} taskId
   */
  async delete(spaceId, taskId) {
    return this.api.delete(`/spaces/${spaceId}/enhancement/task/${taskId}`);
  }

  /**
   * get image task detail
   * @param {String} spaceId
   * @param {String} taskId
   */
  // eslint-disable-next-line class-methods-use-this
  async get(spaceId, taskId) {
    // console.log(spaceId, taskId);
    // return new Promise((resolve) => {
    //   const data = {
    //     source_path: "./train",
    //     updated_at: "1636896878.1416800022",
    //     total: "3",
    //     destination_path: "/nfs/dap/data/goofy/dataset/train3",
    //     name: "dsdas2h",
    //     enhanced: "0",
    //     created_at: "1636896878.1409699917",
    //     status: "on",
    //     id: "b1a08e11-0232-4972-8c2d-7a182e871b26"
    // };
    //   resolve(data);
    // });
    return this.api.get(`/spaces/${spaceId}/enhancement/task/${taskId}`);
  }

  /**
   * revise image
   * @param {String} spaceId
   * @param {String} taskId
   * @param {String} name
   */
  async revise(spaceId, taskId, name) {
    return this.api.patch(`/spaces/${spaceId}/enhancement/task/${taskId}`, name);
  }

  /**
   * save annotation picture
   * @param {String} spaceId
   * @param {String} taskId
   * @param {annotationInfo} data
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
  async save(spaceId, taskId, pictureIndex, data) {
    return this.api.post(`/spaces/${spaceId}/enhancement/task/${taskId}/${pictureIndex}/save`, data, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
  }

  /**
   * get image
   * @param {String} spaceId
   * @param {String} taskId
   * @param {String} pictureIndex
   */
  // eslint-disable-next-line class-methods-use-this
  async getImg(spaceId, taskId, pictureIndex) {
    return this.api.get(`/spaces/${spaceId}/enhancement/task/${taskId}/${pictureIndex}`);
    // console.log(spaceId, taskId, pictureIndex);
    // return new Promise((resolve) => {
    //   const data = {
    //     path: "./train/2_OBMu.jpg", // 图片路由
    //     created_at: "1636896723.9298300743",
    //     destination_path: null,
    //     index: "1",
    //     name: "2_OBMu.jpg",
    //     updated_at: "1636896723.9298799038",
    //     id: "db6019bc-3585-4c6c-9986-543dadfd0b06",
    //     enhancement_task_id: "1a6bdd33-8acb-4909-b43a-d0c54e909bd7"
    // };
    //   resolve(data);
    // });
  }

}

export default new ImageService();
