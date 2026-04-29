/*
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2019-09-23 16:09:40
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-08-02 09:44:02
 */
// codemirror配置
const CODEMIRROR_DEFAULT = {
  styleActiveLine: true, // 当前行背景高亮
  lineNumbers: true, // 显示行数
  line: true,
  indentWithTabs: false, // 自动缩进时不使用 Tab 缩进而是使用空格
  lineWrapping: true,
  theme: '3024-night',
  mode: 'text/x-yaml',
  // readOnly: true,
  extraKeys: {
    // 手动缩进时使用空格替换 Tab
    // 空格的数量由 'indentUnit' 配置决定，默认为 2
    Tab: (cm) => {
      const spaces = Array(cm.getOption('indentUnit') + 1).join(' ')
      cm.replaceSelection(spaces, 'end')
    },
    'Ctrl-Enter': (cm) => {
      cm.setOption('fullScreen', !cm.getOption('fullScreen'))
    }
  }
}

// 关于 deployment  的接口版本，因为可能会随着 k8s 升级而升级，因此单独拿出来
const API_VERSION = 'apps/v1'
// 配置菜单
const MENU_GROUP = [
  '多集群',
  '权限'
]
export {
  CODEMIRROR_DEFAULT,
  API_VERSION,
  MENU_GROUP
}

