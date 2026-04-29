/*
* @Description: APP相关资源统一出口，由于历史原因，有些可以放到common中的也放到app里了
* @Author: pengfei.xu
* */
import action from './action'
import auth from './auth'
import awsRegions from './aws-regions'
import common from './common'
import container from './container'
import sidebar from './sidebar'
import table from './table'
import template from './template'

export default {
  action,
  auth,
  awsRegions,
  common,
  container,
  sidebar,
  table,
  template
}
