/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-11 16:06:55
 * @LastEditors  : mayako
 * @LastEditTime : 2020-02-11 16:23:09
 */
import Mock from 'mockjs'
import { doCustomTimes } from '../src/utils'
import orgData from './data/org-data'
import { treeData } from './data/tree-select'
const Random = Mock.Random

export const getTableData = (req) => {
  const tableData = []
  doCustomTimes(5, () => {
    tableData.push(Mock.mock({
      name: '@name',
      email: '@email',
      createTime: '@date'
    }))
  })
  return tableData
}

export const getDragList = (req) => {
  const dragList = []
  doCustomTimes(5, () => {
    dragList.push(Mock.mock({
      name: Random.csentence(10, 13),
      id: Random.increment(10)
    }))
  })
  return dragList
}

export const uploadImage = req => Promise.resolve()

export const getOrgData = req => orgData

export const getTreeSelectData = req => treeData
