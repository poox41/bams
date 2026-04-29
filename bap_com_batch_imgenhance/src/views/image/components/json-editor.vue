<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-09 16:27:48
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-17 12:59:52
-->
<template>
  <div class="json-editor">
    <textarea ref="textarea" />
  </div>
</template>

<script>
import CodeMirror from 'codemirror'
require('script-loader!jsonlint')
import 'codemirror/mode/javascript/javascript'
import 'codemirror/addon/lint/lint'
import 'codemirror/addon/lint/json-lint'
// 引入css文件
import 'codemirror/lib/codemirror.css'
import 'codemirror/addon/lint/lint.css'
import './codemirror.css' // 自定义样式
// 引入主题 可以从 codemirror/theme/ 下引入多个
import 'codemirror/theme/monokai.css'
// 调整scrollbar样式功能
import 'codemirror/addon/scroll/simplescrollbars.css'
import 'codemirror/addon/scroll/simplescrollbars'
// 搜索功能
// find：Ctrl-F (PC), Cmd-F (Mac)
// findNext：Ctrl-G (PC), Cmd-G (Mac)
// findPrev：Shift-Ctrl-G (PC), Shift-Cmd-G (Mac)
// replace：Shift-Ctrl-F (PC), Cmd-Alt-F (Mac)
// replaceAll：Shift-Ctrl-R (PC), Shift-Cmd-Alt-F (Mac)
import 'codemirror/addon/dialog/dialog.css'
import 'codemirror/addon/dialog/dialog'
import 'codemirror/addon/search/searchcursor'
import 'codemirror/addon/search/search'
import 'codemirror/addon/search/jump-to-line'
import 'codemirror/addon/search/matchesonscrollbar'
import 'codemirror/addon/search/match-highlighter'
// 自动括号匹配功能
import 'codemirror/addon/edit/matchbrackets'

export default {
  name: 'JsonEditor',
  /* eslint-disable vue/require-prop-types */
  props: ['value'],
  data() {
    return {
      jsonEditor: false
    }
  },
  watch: {
    value(value) {
      const editorValue = this.jsonEditor.getValue()
      if (value !== editorValue) {
        this.jsonEditor.setValue(JSON.stringify(this.value, null, 2))
      }
    }
  },
  mounted() {
    // CodeMirror.fromTextArea()中第一个参数是DOM元素，而且必须是textarea元素；第二个参数是可选配置项
    this.jsonEditor = CodeMirror.fromTextArea(this.$refs.textarea, {
      // gutters: ['CodeMirror-lint-markers'],
      lint: true,
      mode: 'application/json', // 语言及语法模式
      theme: '3024-day', // 主题
      line: false, // 显示函数
      lineNumbers: false, // 行数
      lineWrapping: true, // 软换行
      tabSize: 2, // tab宽度
      styleActiveLine: false, // 高亮行功能
      scrollbarStyle: 'overlay', // 调整scrollbar样式功能
      matchBrackets: true // 自动括号匹配功能
    })
    if (this.value) {
      this.jsonEditor.setValue(JSON.stringify(this.value, null, 2))
    } else {
      this.jsonEditor.setValue('')
    }
    this.jsonEditor.on('change', (cm) => {
      this.$emit('changed', cm.getValue())
      this.$emit('input', cm.getValue())
    })
  },
  methods: {
    getValue() {
      return this.value && this.jsonEditor.getValue()
    }
  }
}
</script>

<style lang="scss" scoped>
.json-editor{
  height: 100%;
  position: relative;
}
.json-editor >>> .CodeMirror {
  height: auto;
  min-height: 300px;
}
.json-editor >>> .CodeMirror-scroll{
  min-height: 300px;
}
.json-editor >>> .cm-s-rubyblue span.cm-string {
  color: #F08047;
}
.addbtn{
  margin-bottom: 15px;
  margin-left: 30px;
}
</style>
