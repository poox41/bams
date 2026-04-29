/*
 * @Description: el-input只允许Number输入校验
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-04-13 09:22:21
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-04-13 17:24:40
 */
export default {
  inserted(el, vDir, vNode) {
    // vDir.value 有指令的参数
    let content
    // 按键按下=>只允许输入 数字/小数点
    el.addEventListener('keypress', (event) => {
      const e = event || window.event
      const inputKey = String.fromCharCode(typeof e.charCode === 'number' ? e.charCode : e.keyCode)
      const re = /\d|\./
      content = e.target.value
      // 定义方法,阻止输入
      function preventInput() {
        if (e.preventDefault) {
          e.preventDefault()
        } else {
          e.returnValue = false
        }
      }
      if (!re.test(inputKey) && !e.ctrlKey) {
        preventInput()
      } else if (content.indexOf('.') > 0 && inputKey === '.') {
        // 已有小数点,再次输入小数点
        preventInput()
      }
    })
    // 按键弹起=>并限制最大最小
    el.addEventListener('keyup', (event) => {
      const e = event || window.event
      content = parseFloat(e.target.value)
      if (!content) {
        content = 0.00
      }
      let arg_max = ''
      let arg_min = ''
      if (vDir.value) {
        arg_max = parseFloat(vDir.value.max)
        arg_min = parseFloat(vDir.value.min)
      }
      if (arg_max && content > arg_max) {
        e.target.value = arg_max
        content = arg_max
      }
      if (arg_min && content < arg_min) {
        e.target.value = arg_min
        content = arg_min
      }
    })
    // 失去焦点=>保留指定位小数
    el.addEventListener('focusout', (event) => { // 此处会在 el-input 的 @change 后执行
      const e = event || window.event
      content = parseFloat(e.target.value)
      if (!content) {
        content = 0.00
      }
      // 最小值判断
      if (content < parseFloat(vDir.value.min)) {
        content = vDir.value.min
      }
      // 最大值判断
      if (content > parseFloat(vDir.value.max)) {
        content = vDir.value.max
      }
      // 精确度
      let arg_precision = 0// 默认保留至整数
      if (vDir.value.precision) {
        arg_precision = parseFloat(vDir.value.precision)
      }
      e.target.value = content.toFixed(arg_precision)
    })
  }
}
