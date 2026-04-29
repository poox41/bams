<!--
 * @Description: 新建标签
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-15 16:16:34
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-01-19 11:06:39
-->
<template>
  <el-dialog
    title="新建标签"
    :close-on-click-modal="false"
    width="500px"
    @close="close"
    @create="submitForm"
    :visible="dialogVisible">
    <el-form
      :model="form"
      :rules="rules"
      label-width="70px"
      ref="form"
    >
      <el-form-item
        label="标签名:"
        prop="labelname">
        <el-input
          v-model="form.labelname"
          size="small"
          @keydown="keydown"
          placeholder="请输入标签名">
        </el-input>
      </el-form-item>
    </el-form>
    <!-- footer -->
    <span
      slot="footer"
      class="dialog-footer">
      <el-button
        size="mini"
        @click="close">
        取 消
      </el-button>
      <el-button
        size="mini"
        type="primary"
        :loading="subLoading"
        @click="submitForm">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import ManualAnnotationService from '@/services/manual-annotation.service';

export default {
  name: 'CreateLabel',
  props: {
    annotationId: { type: String, default: '' },
    picId: { type: String, default: '' },
  },
  computed: {
    ...get('space/*')
  },
  data() {
    return {
      form: {},
      dialogVisible: false,
      subLoading: false,
      rules: {
        labelname: [
          { required: true, message: '请输入标签名', trigger: 'blur' },
        ],
      }
    };
  },
  methods: {
    show() {
      this.dialogVisible = true;
    },
    close() {
      this.resetForm();
      this.$emit('close');
    },
    keydown(e) {
      // eslint-disable-next-line
      e.target.value = e.target.value.replace(/[`~!@#$%^&*()_\-+=<>?:"{}|,.\/;'\\[\]·~！@#￥%……&*（）——\-+={}|《》？：“”【】、；‘’，。、]/g, "");
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          const params = {
            name: this.form.labelname,
            annotation_task_id: this.annotationId,
            annotation_picture_id: '',
            tag_info: {}
          };
          this.createLabel(params);
        }
        return false;
      });
    },
    createLabel(params) {
      this.subLoading = true;
      ManualAnnotationService.createTag(this.space.id, params).then(() => {
        this.$emit('toGetTaskTagsList');
        this.close();
      }).finally(() => {
        this.subLoading = false;
      });
    },
    resetForm() {
      this.$refs.form.resetFields();
      this.dialogVisible = false;
    },
  },
};
</script>

<style lang="scss">
.label-input {
  width: 520px !important;
}
</style>
