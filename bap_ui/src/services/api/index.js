import REST from './rest';
import authInterceptor from '@/services/interceptors/auth.interceptor'; // eslint-disable-line
import errorInterceptor from '@/services/interceptors/error.interceptor'; // eslint-disable-line
import unboxingInterceptor from '@/services/interceptors/unboxing.interceptor';

let API_URL = '';

const localNetPath = window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__ // eslint-disable-line
  ? window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__.substring(0, window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__.length - 1) // eslint-disable-line
  : '';
if (process.env.NODE_ENV === 'development') {
  API_URL = process.env.VUE_APP_API_URL; // eslint-disable-line
} else if (process.env.NODE_ENV === 'production') {
  API_URL = window.__POWERED_BY_QIANKUN__ ? localNetPath : '' // eslint-disable-line
}

class APIService extends REST {
  constructor() {
    super(`${API_URL}/v1`);
    console.log('Base Url:', this.endPointURL);
    this.useInterceptor(
      authInterceptor,
      unboxingInterceptor,
      errorInterceptor,
    );
  }

  create(url = this.API_URL, config) {
    const api = new REST(url, config);
    api.useInterceptor(
      authInterceptor,
      unboxingInterceptor,
      errorInterceptor,
    );
    return api;
  }
}

export default new APIService();
