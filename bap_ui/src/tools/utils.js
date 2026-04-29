/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2021-11-19 10:10:01
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-10 11:32:51
 */
import CryptoJS from 'crypto-js';
import store from '@/store/modules/permission';

export default ({
  convertBase64UrlToBlob(urlData) {

    var bytes = window.atob(urlData.split(',')[1]); // 去掉url的头，并转换为byte

    // 处理异常,将ascii码小于0的转换为大于0
    var ab = new ArrayBuffer(bytes.length);
    var ia = new Uint8Array(ab);
    for (let i = 0; i < bytes.length; i += 1) {
        ia[i] = bytes.charCodeAt(i);
    }

    return new Blob([ab], { type: 'image/png' });
  },
  blobToBase64(blob) {
    return new Promise((resolve, reject) => {
      const fileReader = new FileReader();
      fileReader.onload = (e) => {
        resolve(e.target.result);
      };
      // readAsDataURL
      fileReader.readAsDataURL(blob);
      fileReader.onerror = () => {
        reject(new Error('blobToBase64 error'));
      };
    });
  },
  /*
  ** randomWord 产生任意长度随机字母数字组合
  ** randomFlag-是否任意长度 min-任意长度最小位[固定位数] max-任意长度最大位
  */
  randomWord(randomFlag, min, max) {
    let str = '';
    let range = min;
    const arr = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z'];

    // 随机产生
    if (randomFlag) {
      range = Math.round(Math.random() * (max - min)) + min;
    }
    for (let i = 0; i < range; i++) { // eslint-disable-line
      const pos = Math.round(Math.random() * (arr.length - 1));
      str += arr[pos];
    }
    return str;
  },
  // 解密方法
  randomDecrypt(word, iv) {
    const key = CryptoJS.enc.Utf8.parse(iv);
    const decrypt = CryptoJS.AES.decrypt(word, key, { mode: CryptoJS.mode.ECB, padding: CryptoJS.pad.Pkcs7 });
    return CryptoJS.enc.Utf8.stringify(decrypt).toString();
  },
  // 加密方法
  randomEncrypt(word, iv) {
    const key = CryptoJS.enc.Utf8.parse(iv);
    const srcs = CryptoJS.enc.Utf8.parse(word);
    const encrypted = CryptoJS.AES.encrypt(srcs, key, { mode: CryptoJS.mode.ECB, padding: CryptoJS.pad.Pkcs7 });
    return encrypted.toString();
  },
  /* 按钮级权限获取
    * routerName 路由名
    * accessCode 按钮名
  */
  getBtnPermission(routerName, accessCode) {
    const list = store.state.permission.permissions;
    // 拉平整合menu
    const menuList = list.map(x => x.menu).flat();
    // 获取该路由下的权限btn列表
    const routerList = menuList.filter(item => item.route_name === routerName)[0];
    // 判断是否存在该权限
    const isExit = routerList.button.some(item => item.access_code === accessCode);
    return isExit;
  },
  getLocalNetPath() {
    return window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__ // eslint-disable-line
      ? window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__.substring(0, window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__.length - 1) // eslint-disable-line
      : '';
  }
});
