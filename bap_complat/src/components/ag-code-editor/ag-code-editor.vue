<template>
  <div class="ag-code-editor">
    <textarea ref="textarea"></textarea>
  </div>
</template>
<script>
import _ from 'lodash'
import CodeMirror from 'codemirror'
// 主样式
import 'codemirror/lib/codemirror.css'
// 主题
import 'codemirror/theme/idea.css'
// 语言
import 'codemirror/mode/go/go'
import 'codemirror/mode/sql/sql'
import 'codemirror/mode/css/css'
import 'codemirror/mode/pug/pug'
import 'codemirror/mode/php/php'
import 'codemirror/mode/xml/xml'
import 'codemirror/mode/yaml/yaml'
import 'codemirror/mode/ruby/ruby'
import 'codemirror/mode/rust/rust'
import 'codemirror/mode/shell/shell'
import 'codemirror/mode/python/python'
import 'codemirror/mode/groovy/groovy'
import 'codemirror/mode/htmlmixed/htmlmixed'
import 'codemirror/mode/javascript/javascript'
const languages = [
  'Go',
  'SQL',
  'CSS',
  'PUG',
  'PHP',
  'XML',
  'YAML',
  'HTML',
  'Ruby',
  'Rust',
  'Shell',
  'Python',
  'Groovy',
  'JavaScript'
]
let codeEditor = null
export default {
  name: 'AgCodeEditor',
  props: {
    value: {
      type: String,
      default: ''
    },
    language: {
      type: String,
      default: 'JavaScript',
      validator: value => value ? _.includes(languages, value) : true
    },
    readOnly: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      currentValue: this.value,
      currentLanguage: this.language,
      initializeValue: false,
      languageModes: [{
        value: 'css',
        key: 'CSS'
      }, {
        value: 'javascript',
        key: 'JavaScript'
      }, {
        value: 'html',
        key: 'HTML'
      }, {
        value: 'x-python',
        key: 'Python'
      }, {
        value: 'x-sh',
        key: 'Shell'
      }, {
        value: 'x-sql',
        key: 'SQL'
      }, {
        value: 'x-go',
        key: 'Go'
      }, {
        value: 'x-pug',
        key: 'PUG'
      }, {
        value: 'x-php',
        key: 'PHP'
      }, {
        value: 'html',
        key: 'XML'
      }, {
        value: 'x-yaml',
        key: 'YAML'
      }, {
        value: 'x-ruby',
        key: 'Ruby'
      }, {
        value: 'x-rust',
        key: 'Rust'
      }, {
        value: 'x-groovy',
        key: 'Groovy'
      }]
    }
  },
  watch: {
    value(newVal) {
      this.currentValue = newVal
      if (codeEditor && (!this.initializeValue || this.readOnly)) {
        codeEditor.setValue(this.currentValue)
        this.initializeValue = true
      }
    },
    language(newVal) {
      if (this.currentLanguage !== newVal) {
        this.currentLanguage = newVal
        const mode = this.getMode(this.currentLanguage)
        this.changeMode(mode)
      }
    }
  },
  mounted() {
    this.initialize()
  },
  methods: {
    initialize() {
      codeEditor = CodeMirror.fromTextArea(this.$refs.textarea, {
        tabSize: 2,
        theme: 'idea',
        lineNumbers: true,
        styleActiveLine: true,
        matchBrackets: true,
        readOnly: this.readOnly,
        inputStyle: 'contenteditable'
      })
      codeEditor.setValue(this.currentValue)
      codeEditor.on('change', (editor) => {
        this.currentValue = editor.getValue()
        this.$emit('input', this.currentValue)
      })
      if (_.eq('HTML', this.language)) {
        codeEditor.htmlMode(true)
      }
      const mode = this.getMode(this.currentLanguage)
      codeEditor.setOption('mode', `text/${mode}`)
      codeEditor.refresh()
    },
    changeMode(mode) {
      if (codeEditor) {
        codeEditor.setOption('mode', `text/${mode}`)
        codeEditor.refresh()
        const language = this.getLanguage(mode)
        this.$emit('on-language-change', language)
      }
    },
    getMode(language) {
      const mode = _.find(this.languageModes, { key: language })
      return mode ? mode.value : null
    },
    getLanguage(mode) {
      const language = _.find(this.languageModes, { value: mode })
      return language ? language.key : null
    },
    refresh() {
      codeEditor && codeEditor.refresh()
    }
  }
}
</script>
<style>
  .CodeMirror-hscrollbar::-webkit-scrollbar { /*滚动条整体样式*/
    height: 8px;
  }

  .CodeMirror-hscrollbar::-webkit-scrollbar-thumb { /*滚动条里面小方块*/
    border-radius: 8px;
    background: #999999;
  }

  .CodeMirror-hscrollbar::-webkit-scrollbar-track { /*滚动条里面轨道*/
    border-radius: 8px;
    background: #ededed;
  }

</style>
