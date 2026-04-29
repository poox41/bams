<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 1985-10-26 16:15:00
 * @LastEditors: mayako
 * @LastEditTime: 2021-08-25 15:15:59
-->
<template>
  <div class="hometest">
    home
    <div id="jsoneditor"></div>
    <code-editor ref="editor" v-model="codeString" language="JavaScript" />
    <div id="myDomId" style="width:55vw"></div>
  </div>
</template>

<script>
import JSONEditor from 'jsoneditor-m'
import SwaggerUI from 'swagger-ui'
import AgCodeEditor from '@/components/ag-code-editor'
export default {
  name: 'Home',
  components: {
    'code-editor': AgCodeEditor
  },
  data () {
    return {
      editor: '',
      codeString: '',
      code: {
        'openapi': '3.0.0',
        'info': {
          'title': 'Sample API',
          'description': 'Optional multiline or single-line description in [CommonMark](http:\/\/commonmark.org\/help\/) or HTML.',
          'version': '0.1.9'
        },
        'servers': [
          {
            'url': 'http:\/\/api.example.com\/v1',
            'description': 'Optional server description, e.g. Main (production) server'
          },
          {
            'url': 'http:\/\/staging-api.example.com',
            'description': 'Optional server description, e.g. Internal staging server for testing'
          }
        ],
        'paths': {
          '\/users': {
            'get': {
              'summary': 'Returns a list of users.',
              'description': 'Optional extended description in CommonMark or HTML.',
              'responses': {
                '200': {
                  'description': 'A JSON array of user names',
                  'content': {
                    'application\/json': {
                      'schema': {
                        'type': 'array',
                        'items': {
                          'type': 'string'
                        }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
  },
  watch: {
    // TODO:当内容发生变化时，重新设置state里的对象内容,以前用这个做应用内容传递，现在改成了prop。具体用哪个仁者见仁智者见智
    codeString(value, oldValue) {
      this.code = JSON.parse(value)
      this.ui()
    }
  },
  mounted () {
    console.log(this.$cStorage)
    this.codeString = JSON.stringify(this.code, null, '\t')
    // this.ui()
    this.jsonedit()
  },
  methods: {
    jsonedit () {
      const container = document.getElementById('jsoneditor')
      const options = {
        newMenus: [
          {
            text: 'test',
            title: 'test',
            className: 'jsoneditor-remove',
            click: function (node) {
              console.log(this)
              console.log(node)
              const { setNode } = window.wex.mapMutations
              setNode({
                type: node.type,
                value: node.value,
                t: Math.random(0, 99999)
              })
            }
          }
        ],
        templates: [
          {
            text: 'Person',
            title: 'Insert a Person Node',
            className: 'jsoneditor-type-object',
            field: 'PersonTemplate',
            value: {
              'firstName': 'John',
              'lastName': 'Do',
              'age': 28
            }
          },
          {
            text: 'Address',
            title: 'Insert a Address Node',
            field: 'AddressTemplate',
            value: {
              'street': '',
              'city': '',
              'state': '',
              'ZIP code': ''
            }
          }
        ],
        autocomplete: {
          getOptions: function () {
            return [
              'apple',
              'cranberry',
              'raspberry',
              'pie',
              'mango',
              'mandarine',
              'melon',
              'appleton'
            ]
          }
        }
      }
      const json = {
        'array': [{ 'field1': 'v1', 'field2': 'v2' }, 2, 3],
        'boolean': true,
        'null': null,
        'number': 123,
        'object': { 'a': 'b', 'c': 'd' },
        'string': 'Hello World'
      }
      this.editor = new JSONEditor(container, options, json)
      window.wex.on('node', (oj) => {
        this.open(oj)
      }, this)
    },
    ui () {
      SwaggerUI({
        dom_id: '#myDomId',
        spec: this.code
      })
    },
    open (node) {
      if (node) {
        this.$alert(`${node.value}`, `${node.type}`, {
          confirmButtonText: '确定',
          callback: (action) => {
            this.$message({
              type: 'info',
              message: `action: ${action}`
            })
          }
        })
      }
    }
  }
}
</script>
<style scoped>
.hometest {
  height: 100vh;
}
</style>
