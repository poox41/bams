/*
* @Description: components资源统一出口，所有组件中的i18n都要在这里输出
* @Author: pengfei.xu
* */
// daoStyle 组件
import daoStyle from './dao-style'
// dce 组件
import addImage from './add-image'
import appAudit from './app-audit'
import appContainer from './app-container'
import appFsMount from './app-fs-mount'
import appLb from './app-lb'
import appPackage from './app-package'
import appSchedule from './app-schedule'
import appUpdateConfig from './app-update-config'
import btn from './btn'
import clusterSelect from './cluster-select'
import composeEditor from './compose-editor'
import configFile from './config-file'
import configMap from './config-map'
import confirmDialog from './confirm-dialog'
import containerEnv from './container-env'
import createStorageSource from './create-storage-source'
import createVolume from './create-volume'
import customIcon from './custom-icon'
import fileSelect from './file-select'
import globalNavigator from './global-navigator'
import healthCheck from './health-check'
import highAvail from './high-avail'
import inputNumber from './input-number'
import keyValueEditor from './key-value-editor'
import languageSetting from './language-setting'
import log from './log'
import memoryInput from './memory-input'
import podList from './pod-list'
import secretList from './secret-list'
import segments from './segments'
import selfCheck from './self-check'
import staticIpDispatch from './staticIp-dispatch'
import tableView from './table-view'
import teamList from './team-list'
import tenantSelect from './tenant-select'

export default {
  ...daoStyle,
  addImage,
  appAudit,
  appContainer,
  appFsMount,
  appLb,
  appPackage,
  appSchedule,
  appUpdateConfig,
  btn,
  clusterSelect,
  composeEditor,
  configFile,
  configMap,
  confirmDialog,
  containerEnv,
  createStorageSource,
  createVolume,
  customIcon,
  fileSelect,
  globalNavigator,
  healthCheck,
  highAvail,
  inputNumber,
  keyValueEditor,
  languageSetting,
  log,
  memoryInput,
  podList,
  secretList,
  segments,
  selfCheck,
  staticIpDispatch,
  tableView,
  teamList,
  tenantSelect
}
