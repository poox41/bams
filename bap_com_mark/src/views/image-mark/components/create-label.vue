<!--
 * @Description: 新建标签
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-15 16:16:34
 * @LastEditors: lym
 * @LastEditTime: 2024-08-22 17:24:13
-->
<template>
  <el-dialog :title="$t('common.addLabel')" width="500px" :close-on-click-modal="false" :visible="dialogVisible" @close="close" @create="submitForm">
    <el-form ref="form" :model="form" :rules="rules" label-width="100px" @submit.native.prevent>
      <el-form-item :label="$t('common.labelName')" prop="labelname">
        <el-input v-model="form.labelname" size="medium" maxlength="45" :placeholder="$t('common.labelTip')" @keydown="keydown">
        </el-input>
      </el-form-item>
    </el-form>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="close">
        {{ $t('common.cancel1') }}
      </el-button>
      <el-button size="mini" type="primary" :loading="subLoading" @click="submitForm">
        {{ $t('common.confirm') }}
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
// import { get } from 'vuex-pathify';
import { createTag } from '@/api/image.service'
import { _localStorage } from '@/plugins/storage'
export default {
  name: 'CreateLabel',
  props: {
    annotationId: { type: String, default: '' },
    picId: { type: String, default: '' }
  },
  data() {
    return {
      form: {
        labelname: ''
      },
      dialogVisible: false,
      subLoading: false,
      spaceId: _localStorage.space_id
      // space: {
      //   id: 'aa1ef62b-ac37-426d-9050-afd945bbeafc'
      // }
    }
  },
  computed: {
    // ...get('space/*')
    rules() {
      return {
        labelname: [
          {
            required: true,
            message: this.$t('common.labelTip'),
            trigger: 'blur'
          },
          {
            pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/,
            message: this.$t('common.labelRule1')
          }
        ]
      }
    }
  },
  methods: {
    show() {
      this.dialogVisible = true
    },
    close() {
      this.resetForm()
      this.$emit('close')
    },
    keydown(e) {
      // eslint-disable-next-line
      e.target.value = e.target.value.replace(/[`~!@#$%^&*()_\-+=<>?:"{}|,.\/;'\\[\]·~！@#￥%……&*（）——\-+={}|《》？：“”【】、；‘’，。、]/g, "");
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          const params = {
            name: this.form.labelname
            // annotation_picture_id: '',
            // tag_info: {}
          }
          this.createLabel(params)
        }
        return false
      })
    },
    createLabel(params) {
      this.subLoading = true

      const annotation_task_id = this.annotationId
      createTag(this.spaceId, annotation_task_id, params).then(() => {
        this.$message({
          showClose: true,
          message: this.$t('common.addSuccess'),
          type: 'success'
        })
        this.$emit('toGetTaskTagsList')
        this.close()
      }).finally(() => {
        this.subLoading = false
      })
    },
    resetForm() {
      this.$refs.form.resetFields()
      this.dialogVisible = false
    }
  }
}
</script>

<style lang="scss">
.label-input {
  width: 520px !important;
}
</style>
