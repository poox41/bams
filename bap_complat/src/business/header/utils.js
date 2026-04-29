/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-03-03 16:03:23
 * @LastEditors: mayako
 * @LastEditTime: 2020-03-03 19:18:49
 */
export const showTitle = (item, vm) => {
  console.log(item)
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
