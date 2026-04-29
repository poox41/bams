<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-05-26 14:39:04
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-27 10:22:47
-->
<template>
  <div class="algorithm-editor">
    <div class="algorithm-editor-content" ref="configWrap">
      <codemirror v-model="content" :options="options"  ref="cm" @input="inputChange"></codemirror>

    </div>
    <div class="operate-btn">
      <el-button type="primary" size="small" @click="submitFileContent" :loading="submitLaoding">保存</el-button>
      <el-button @click="cancel" size="small">取消</el-button>
    </div>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import AlgorithmService from '@/services/algorithm-new.service';
import { codemirror } from 'vue-codemirror';
import "codemirror/mode/python/python.js"; // eslint-disable-line
// 引入css文件
import 'codemirror/lib/codemirror.css' // eslint-disable-line
// 引入主题 可以从 codemirror/theme/ 下引入多个
import 'codemirror/theme/monokai.css' // eslint-disable-line
// 引入语言模式 可以从 codemirror/mode/ 下引入多个
// 调整scrollbar样式功能
import 'codemirror/addon/scroll/simplescrollbars.css' // eslint-disable-line
import 'codemirror/addon/scroll/simplescrollbars' // eslint-disable-line
// 搜索功能
// find：Ctrl-F (PC), Cmd-F (Mac)
// findNext：Ctrl-G (PC), Cmd-G (Mac)
// findPrev：Shift-Ctrl-G (PC), Shift-Cmd-G (Mac)
// replace：Shift-Ctrl-F (PC), Cmd-Alt-F (Mac)
// replaceAll：Shift-Ctrl-R (PC), Shift-Cmd-Alt-F (Mac)
import 'codemirror/addon/dialog/dialog.css' // eslint-disable-line
import 'codemirror/addon/dialog/dialog' // eslint-disable-line
import 'codemirror/addon/search/searchcursor' // eslint-disable-line
import 'codemirror/addon/search/search' // eslint-disable-line
import 'codemirror/addon/search/jump-to-line' // eslint-disable-line
import 'codemirror/addon/search/matchesonscrollbar' // eslint-disable-line
import 'codemirror/addon/search/match-highlighter' // eslint-disable-line
// 自动括号匹配功能
import 'codemirror/addon/edit/matchbrackets' // eslint-disable-line

export default {
  components: {
    codemirror
  },
  data() {
    return {
      // 需编辑和显示的内容
      content: '',
      // 默认配置
      options: {
        mode: 'python',
        tabSize: 4, // 缩进格式
        theme: 'monokai', // 指定主题，对应主题库 JS 需要提前引入  rubyblue
        lineNumbers: true, // 是否显示行号
        // 指定语言类型,如果需要编辑和显示其他语言,需要import语言js然后修改此配置
        line: true,
        styleActiveLine: true, // 高亮选中行
        // 是否为只读,如果为"nocursor" 不仅仅为只读 连光标都无法在区域聚焦
        readOnly: false,
        hintOptions: {
          completeSingle: true // 当匹配只有一项的时候是否自动补全
        },
        lineWrapping: true, // 软换行
        // scrollbarStyle: 'overlay', // 调整scrollbar样式功能
        matchBrackets: true, // 自动括号匹配功能
        gutters: ["CodeMirror-linenumbers", "CodeMirror-foldgutter", "CodeMirror-lint-markers"],
        foldGutter: true, // 启用行槽中的代码折叠
      },
      algorId: '',
      breadLabel: '',
      submitLaoding: false
    };
  },
  computed: {
    ...get('space/*'),
  },
  mounted() {
    const { algorId, breadLabel } = this.$route.params;
    this.algorId = algorId;
    this.breadLabel = breadLabel;
    // yaml输入
    // this.$refs.cm.codemirror.on('change', (cm) => {
    //   this.content = cm.getValue();
    // });
    // 输入框高度
    const cmheight = this.$refs.configWrap.clientHeight;
    console.log(this.$refs, cmheight);
    this.$refs.cm.codemirror.setSize('auto', `${cmheight}px`);
    this.$nextTick(() => {
      // 获取代码
      this.getFileContent();
      // 监听浏览器窗口大小改变
      window.addEventListener('resize', () => {
        // 浏览器变化执行动作
        if (this.$refs.cm && this.$refs.cm.codemirror) {
          this.$refs.cm.codemirror.setSize('auto', `${cmheight}px`);
        }
      });
    });
  },
  methods: {
    getFileContent() {
      // 获取代码
      const file_path = window.localStorage.getItem('DAP_EDITOR_PATH');
      AlgorithmService.getFileContent(this.space.id, this.algorId, file_path, this.breadLabel).then((res) => {
        this.content = res.data.content;
      }).catch(() => {
        this.content = '';
      });
    },
    // 编辑输入，格式校验等
    inputChange(content) {
      this.$nextTick(() => {
        if (!content) {
          return;
        }
        console.log(content);
        // let isYaml = false
        // try {
        //   isYaml = !!jsyaml.safeLoadAll(content)
        //   console.log('yaml正确性', isYaml)
        //   this.showYamlMessage()
        // } catch (e) {
        //   this.showYamlMessage(e && e.message, true)
        // }
      });
    },
    submitFileContent() {
      this.submitLaoding = true;
      const file_path = window.localStorage.getItem('DAP_EDITOR_PATH');
      const params = {
        content: this.content
      };
      AlgorithmService.updateFileContent(this.space.id, this.algorId, file_path, this.breadLabel, params).then(() => {
        this.$message.success('保存成功');
      }).finally(() => {
        this.submitLaoding = false;
      });
    },
     // 取消保存
    cancel() {
      this.$router.go(-1);
    }
  }
};
</script>
<style lang="scss" scoped>
.algorithm-editor {
  width: 100%;
  padding-left: 20px;
  height: calc(100% - 110px);
  box-sizing: border-box;
  .algorithm-editor-content {
    margin-top: 10px;
    background: #fff;
    height: 100%;
  }
  .operate-btn {
    margin-top: 30px;
  }
}
</style>
