<!--
 * @Description: 删除标签
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-17 10:25:44
 * @LastEditors: lym
 * @LastEditTime: 2024-08-22 17:30:09
-->
<template>
  <el-dialog :title="$t('common.delLabel')" width="400px" :visible="dialogVisible" @close="close" @create="deleteLabel">
    <el-table ref="multipleTable" :data="tagsList" height="300px" border @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55">
      </el-table-column>
      <el-table-column :label="$t('common.labelName')">
        <template slot-scope="scope">{{ scope.row.name }}</template>
      </el-table-column>
    </el-table>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="close">
        {{ $t('common.cancel1') }}
      </el-button>
      <el-button size="mini" type="primary" @click="deleteLabel">
        {{ $t('common.confirm') }}
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
// import { get } from 'vuex-pathify';
import { deleteTag } from '@/api/image.service'
import { _localStorage } from '@/plugins/storage'
export default {
  name: 'DeleteLabel',
  props: {
    annotationId: { type: String, default: '' },
    tagsList: { type: Array, default: () => [] }
  },
  data() {
    return {
      multipleSelection: [],
      dialogVisible: false,

      spaceId: _localStorage.space_id
    }
  },
  computed: {
    // ...get('space/*')
  },
  methods: {
    show() {
      this.dialogVisible = true
      console.log(this.tagsList)
    },
    close() {
      this.$refs.multipleTable.clearSelection()
      this.multipleSelection = []
      this.dialogVisible = false
    },
    handleSelectionChange(val) {
      this.multipleSelection = val
    },
    deleteLabel() {
      if (this.multipleSelection.length > 0) {
        const delArr = this.multipleSelection.map(item => item.name)
        const params = {
          labels: delArr.join(','),
          force: 'False'
        }
        this.$confirm(this.$t('common.isDeleteLabel'), this.$t('common.delLabel'), {
          confirmButtonText: this.$t('common.confirm'),
          cancelButtonText: this.$t('common.cancel1'),
          type: 'warning'
        }).then(() => {
          deleteTag(this.spaceId, this.annotationId, params).then((res) => {
            const msg = res.data.data.Warning
            if (msg) {
              this.$confirm(this.$t('common.isUsed'), this.$t('common.delLabel'), {
                confirmButtonText: this.$t('common.confirm'),
                cancelButtonText: this.$t('common.cancel1'),
                type: 'warning'
              }).then(() => {
                const paramsSub = {
                  labels: delArr.join(','),
                  force: 'True'
                }
                deleteTag(this.spaceId, this.annotationId, paramsSub).then(() => {
                  this.$message({
                    showClose: true,
                    message: this.$t('common.delSuccess'),
                    type: 'success'
                  })
                  this.$emit('toGetTaskTagsList')
                  this.close()
                })
              }).catch(() => {
                console.log('取消')
              })
            } else {
              this.$message({
                showClose: true,
                message: this.$t('common.delSuccess'),
                type: 'success'
              })
              this.$emit('toGetTaskTagsList')
              this.close()
            }
          })
        }).catch(() => {
          console.log('取消')
        })
      } else {
        this.$message({
          showClose: true,
          message: this.$t('common.checkLabel'),
          type: 'warning'
        })
      }
    }
  }
}
</script>

<style lang="scss">
.label-input {
  width: 520px !important;
}
</style>
