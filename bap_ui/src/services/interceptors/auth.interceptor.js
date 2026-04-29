/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-10 17:57:33
 * @LastEditors: Tentel
 * @LastEditTime: 2023-02-02 11:09:50
 */
import StorageService from '@/services/storage.service';
import store from '../../store/modules/space';
import Cookies from 'js-cookie';

/**
 * auth service handle global authrization.
 */
export default {
  request(config) {
    const params = config;
    const token = StorageService.getToken();
    // console.log('store', store);
    if (params.url !== '/login' && params.url !== '/settings/theme') {
      params.headers.Authorization = `Bearer ${token}`;
      // qiankun下增加此项
      if (window.__POWERED_BY_QIANKUN__ || Cookies.get('OAUTH_TYPE')) { // eslint-disable-line
        params.headers.AuthorizationType = Cookies.get('OAUTH_TYPE');
      }
      // 租户视图，添加参数AuthorizationSpace：租户id
      if (store.state.isUserViewer && params.url !== '/user/info' && params.url !== '/organizations/spaces' && params.url !== '/user/permissions') {
        params.headers.AuthorizationSpace = store.state.space.id || JSON.parse(window.localStorage.getItem('SPACE')).id;
      }
    }
    return params;
  },
};
