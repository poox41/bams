import { first } from 'lodash';
import store from '@/store/index';
import StorageService from './storage.service';
import APIService from './api'; // eslint-disable-line

class AuthService {
  constructor() {
    this.api = APIService;
  }

  /**
   * login
   * @param {Object} data
   * data.username {String}
   * data.password {String}
   */
  async login(data) {
    return this.api.post('/login', data).then((res) => {
      const authToken = res.token;
      store.dispatch('auth/setAuthToken', authToken);
      StorageService.saveToken(authToken);
      return authToken;
    });
  }

  /**
   * 获取用户信息
   */
  async getUserInfo() {
    return this.api.get('/user/info').then((res) => {
      const data = res;
      const authToken = StorageService.getToken();
      if (authToken) {
        store.dispatch('auth/setAuthToken', authToken);
      }
      store.dispatch('auth/setUserInfo', data);
      StorageService.saveUser(data);
      return data;
    });
  }

  /**
   * 获取所有的租户 执行保存操作
   */
  async getALlSpaces() {
    // http://192.168.101.7:30447/v1/user/spaces
    return this.api.get('/spaces/users').then((res) => {
      const spacesList = res;
      const space = first(spacesList);
      if (space) {
        StorageService.saveSpace(space);
      }
      if (spacesList) {
        StorageService.saveSpaces(spacesList);
      }
      store.dispatch('space/setSpace', space);
      store.dispatch('space/setSpaces', spacesList);
      return spacesList;
    });
  }

  /**
   * 获取所有的租户
   */
  async getSpacesList(data) {
    // http://192.168.101.7:30447/v1/user/spaces
    return this.api.get('/organizations', data);
  }

  /**
   * 获取用户当前关联的所有的租户
  */
  async getUserSpaces() {
    // http://192.168.101.7:30447/v1/user/spaces
    return this.api.get('/organizations/spaces').then((res) => {
      const spacesList = res;
      // 过滤没有项目组的租户
      const list = spacesList.filter(item => item.spaces && item.spaces.length);
      if (!list.length) {
        return '';
      }
       // 当缓存中没有租户或者有租户但在最新接口中查不到时，重新设置第一项为默认租户
      if (!StorageService.getTenant() || (StorageService.getTenant() && !list.find(item => item.id === StorageService.getTenant().id))) {
        const tenant = first(list);
        if (tenant) {
          StorageService.saveTenant(tenant);
        }
        store.dispatch('space/setTenant', tenant);
        // 当缓存中没有项目组或者有项目组但在最新接口中查不到时，重新设置第一项为默认项目组
        if (!StorageService.getSpace() || (StorageService.getSpace() && !tenant.spaces.find(item => item.id === StorageService.getSpace().id))) {
          const space = tenant ? first(tenant.spaces) : {};
          if (space) {
            StorageService.saveSpace(space);
          }
          store.dispatch('space/setSpace', space);
        }
      }


      if (spacesList) {
        StorageService.saveSpaces(list);
      }

      store.dispatch('space/setSpaces', list);

      return spacesList;
    });
  }

  logout() {// eslint-disable-line
    const clearCache = () => {
      store.dispatch('auth/setAuthToken', {});
      store.dispatch('space/setSpaces', []);
      store.dispatch('space/setSpace', {});
      store.dispatch('space/setTenant', {});
      store.dispatch('router/setBreadcrumbList', []);
      store.dispatch('permission/setError_info', '');
      if (!window.__POWERED_BY_QIANKUN__) {  // eslint-disable-line
        StorageService.clear();
        window.localStorage.clear();
        window.routerTT.history.push({ name: 'Login' });
      } else {
        window.history.pushState('', '', '/failure');
      }
    };
    if (window.__POWERED_BY_QIANKUN__) { // eslint-disable-line
      clearCache();
    } else {
      const data = { refresh_token: window.localStorage.getItem('AUTH_TOKEN') };
      return this.api.post('/logout', data).then(() => {
        clearCache();
      });
    }

  }

  /**
   * 获取动态样式设置
   * @param {Object} data
   * data.username {String}
   * data.password {String}
   */
  async getStyleOption() {
    return this.api.get(`/settings/theme`);
  }
}

export default new AuthService();
