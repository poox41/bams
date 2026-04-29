/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-10 15:47:08
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-18 11:17:39
 */

import store from '@/store/index';
import StorageService from './storage.service';
import APIService from './api';

class PerimissionService {
  constructor() {
    this.api = APIService;
  }

  async getPermission(space_id) {
    return this.api.get(`/user/role/permissions?space_id=${space_id}`).then((res) => {
      const permission = res;
      // 权限路由处理
      const listForJudge = [// 维护有多个不同query的二级菜单数组
        {
          route_name: 'DataWorkSpaceList',
          button: 'workspace.query',
        },
        {
          route_name: 'ModelRepoList',
          button: 'modelRepo.query',
        }
      ];
      let filesystem_permission = "readonly";
      permission.permissions.forEach((element, i) => {
        element.menu.forEach((menuList, j) => {
          let buttonAll = '';
          menuList.button.forEach((buttonList) => {
            buttonAll += buttonList.access_code;
            if (buttonList.access_code === "fileSystem.manage" && buttonList.mode === "readwrite") {
              filesystem_permission = "readwrite";
            }
          });
          // 判断有无query，fileSystem只有manage权限目前
          if (buttonAll.indexOf("query") === -1 && buttonAll.indexOf("fileSystem") === -1) {
            element.menu.splice(j, 1);
          }
          // 有多个query则单独判断
          listForJudge.forEach((item) => {
            if (menuList.route_name === item.route_name) {
              if (buttonAll.indexOf(item.button) === -1) {
                element.menu.splice(j, 1);
              }
            }
          });
        });
        if (element.menu.length === 0) { // 如果二级菜单为空，一级菜单也去掉
          permission.permissions.splice(i, 1);
        }
      });

      store.dispatch('permission/setPermission', permission);
      StorageService.savePermission(permission);
      StorageService.saveFilesystemPermission(filesystem_permission);
      return permission;
    });
  }
}
export default new PerimissionService();
