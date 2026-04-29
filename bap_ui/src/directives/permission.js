/* eslint-disable no-param-reassign */
/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-09 16:44:26
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-22 10:37:32
 */
import store from '@/store/modules/permission';
// import storageService from '../services/storage.service';

export default {
  inserted(el, bindling) {
    // bindling.value为指令的access_code
    // bindling.arg为指令的route_name
    var list = store.state.permission.permissions;
    var buttonLIST = [];
    // list.forEach((item) => {
    //   if (item.route_name === bindling.arg) {
    //     buttonLIST = item.button;
    //   }
    //   if (item.menu) {
    //     item.menu.forEach((item2) => {
    //       if (item2.route_name === bindling.arg) {
    //         buttonLIST = item2.button;
    //       }
    //     });
    //   }
    // });
    // 改为递归调用
    function addButton(li) {
      li.forEach((item) => {
        if (item.route_name === bindling.arg) {
          buttonLIST = item.button;
        }
        if (item.menu) {
          addButton(item.menu);
        }
      });
    }
    addButton(list);
    const pers = [];
    buttonLIST.forEach((item) => {
      pers.push(item.access_code);
    });
    const perVal = bindling.value;
      if (bindling.value) {
        const hasPer = pers.some(item => item === perVal);
        if (!hasPer) {
            // el.style.display = "none";
            el.parentNode.removeChild(el);
        }
      }
  }
};
