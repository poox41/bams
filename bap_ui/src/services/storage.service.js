import Storage from '@/config/storage';
import Cookies from 'js-cookie';
import { LS_KYES } from '@/config/constants';

/**
 * all localStorage/sessionStorage operatino in this service.
 * @private private class using in auth.service
 * @kind cache.service
 */
class StorageCache {
  constructor() {
    this.store = Storage.getLocalStorage();
  }

  // clear

  clear() {
    this.store.clear();
  }

  saveFilesystemPermission(filesystem_permission) {
    return this.store.set(LS_KYES.FILESYSTEM_PERMISSION, filesystem_permission);
  }

  getFilesystemPermission() {
    return this.store.get(LS_KYES.FILESYSTEM_PERMISSION);
  }

  // permission

  savePermission(permission) {
    return this.store.set(LS_KYES.PERMISSION, permission);
  }

  getPermission() {
    return this.store.get(LS_KYES.PERMISSION);
  }

  removePermission() {
    return this.store.remove(LS_KYES.PERMISSION);
  }

  saveErrorInfo(error_info) {
    return this.store.set(LS_KYES.ERRORINFO, error_info);
  }

  getErrorInfo() {
    return this.store.get(LS_KYES.ERRORINFO);
  }

  removeErrorInfo() {
    return this.store.remove(LS_KYES.ERRORINFO);
  }
  // user

  saveUser(user) {
    return this.store.set(LS_KYES.USER, user);
  }

  getUser() {
    return this.store.get(LS_KYES.USER);
  }

  removeUser() {
    return this.store.remove(LS_KYES.USER);
  }

  // token

  saveToken(token) {
    return this.store.set(LS_KYES.TOKEN, token);
  }

  getToken() {
    return this.store.get(LS_KYES.TOKEN) || Cookies.get('hollyToken');
  }

  removeToken() {
    return this.store.remove(LS_KYES.TOKEN);
  }

  // activeName
  getActive() {
    return this.store.get(LS_KYES.ACTIVE);
  }

  saveActive(activeName) {
    this.store.set(LS_KYES.ACTIVE, activeName);
  }

  removeActive() {
    this.store.remove(LS_KYES.ACTIVE);
  }

  // spaces
  getSpaces() {
    return this.store.get(LS_KYES.SPACES);
  }

  saveSpaces(spaces) {
    this.store.set(LS_KYES.SPACES, spaces);
  }

  removeSpaces() {
    this.store.remove(LS_KYES.SPACES);
  }

  // space
  getSpace() {
    return this.store.get(LS_KYES.SPACE);
  }

  saveSpace(space) {
    this.store.set(LS_KYES.SPACE, space);
  }

  getTenant() {
    return this.store.get(LS_KYES.TENANT);
  }

  saveTenant(tenant) {
    this.store.set(LS_KYES.TENANT, tenant);
  }

  removeSpace() {
    this.store.remove(LS_KYES.SPACE);
  }

  getProject() {
    return this.store.get(LS_KYES.PROJECT);
  }

  saveProject(project) {
    this.store.set(LS_KYES.PROJECT, project);
  }

  removeProject() {
    this.store.remove(LS_KYES.PROJECT);
  }

  // bread
  saveBread(list) {
    return this.store.set(LS_KYES.BREAD, list);
  }

  getBread() {
    return this.store.get(LS_KYES.BREAD);
  }

  removeBread() {
    return this.store.remove(LS_KYES.BREAD);
  }
}

export default new StorageCache();
