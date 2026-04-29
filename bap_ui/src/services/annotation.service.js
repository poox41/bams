/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-13 09:51:29
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-01-14 17:05:29
 */

import APIService from './api';

class AnnotationService {
  constructor() {
    this.api = APIService;
  }

  // get list of annotation
  async list({ space_id, ...args }) {
    return this.api.get(`/spaces/${space_id}/annotation_task/multi`, { ...args, search_mode: 'like' });
  }
}

export default new AnnotationService();
