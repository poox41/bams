/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-09 16:40:43
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-24 10:15:39
 */
import permission from "./permission";
import loadmore from "./loadmore";

const directives = {
  permission,
  loadmore
};

export default {
  install(Vue) {
    Object.keys(directives).forEach((key) => {
      Vue.directive(key, directives[key]);
    });
  }
};
