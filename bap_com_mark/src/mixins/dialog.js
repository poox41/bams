/*
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2021-02-03 15:00:47
 * @LastEditors: gezuxia
 * @LastEditTime: 2021-04-19 15:43:36
 */
export default {
  name: 'DialogParams',
  props: {
    width: { type: String, default: '' },
    dialogTitle: { type: String, default: '' },
    isDialogVisible: { type: Boolean, default: false },
    appendToBody: { type: Boolean, default: true }
  },
  data() {
    return {
      dialogVisible: this.isDialogVisible
    }
  },
  watch: {
    isDialogVisible: {
      immediate: true,
      handler(newV) {
        this.dialogVisible = newV
      }
    }
  },
  methods: {
    OnReset() {
      this.$refs.form.resetFields()
    },

    OnSubmit(form) {
      this.$refs.form.validate((valid) => {
        if (valid) {
          this.$emit('onSubmit', this.formData)
        } else {
          console.log('false')
        }
      })
    },

    /* close dialog */
    OnClose() {
      this.OnReset()
      this.$emit('update:is-dialog-visible', false)
      this.$emit('close')
    }
  }
}
