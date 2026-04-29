/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-03-03 16:03:23
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-15 14:06:54
 */
export const showTitle = (item, vm) => {
  let hasKey = ''
  if (vm.$i18n) {
    hasKey = vm.$te('sidebar.' + item.name)
  } else {
    return item.name
  }

  if (hasKey) {
    // $t :this method from vue-i18n, inject in @/lang/index.js
    const translatedTitle = vm.$t('sidebar.' + item.name)

    return translatedTitle
  }
  return item.name
}
