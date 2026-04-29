/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-24 14:43:55
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-01-05 10:48:52
 */
import { DATASET_TYPE, ANNOTATION_TYPE, NEW_DATA_TYPE } from '@/config/constants';

const typeMap = {
  [DATASET_TYPE.STRUCTURE]: '结构化数据',
  [DATASET_TYPE.UNSTRUCTURE]: '非结构化数据',
  [ANNOTATION_TYPE.IMG_DETECT]: '图片检测',
  [ANNOTATION_TYPE.IMG_CLASSIFICATION]: '图片分类',
  [ANNOTATION_TYPE.TEXT_DETECT]: '文本检测',
  [ANNOTATION_TYPE.TEXT_CLASSIFICATION]: '文本分类',
  [NEW_DATA_TYPE.IMAGE]: '图片',
  [NEW_DATA_TYPE.TEXT]: '文本',
};

export default function datasetTypeFilter(status) {
  return typeMap[status] || '';
}
