<!--
 * @Description: 删除标签
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-17 10:25:44
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-14 11:06:26
-->
<template>
  <el-dialog
    title="删除标签"
    :close-on-click-modal="false"
    width="400px"
    @close="close"
    @create="deleteLabel"
    :visible="dialogVisible">
    <el-table

      ref="multipleTable"
      :data="tagsList"
      height="300px"
      border
      @selection-change="handleSelectionChange">
      <el-table-column
        type="selection"
        width="55">
      </el-table-column>
      <el-table-column
        label="标签名"
        >
        <template slot-scope="scope">{{ scope.row.name }}</template>
      </el-table-column>
    </el-table>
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
        @click="deleteLabel">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import ManualAnnotationService from '@/services/manual-annotation.service';

export default {
  name: 'DeleteLabel',
  props: {
    annotationId: { type: String, default: '' },
    tagsList: { type: Array, default: () => [] }
  },
  computed: {
    ...get('space/*')
  },
  data() {
    return {
      multipleSelection: [],
      dialogVisible: false,
    };
  },
  methods: {
    show() {
      this.dialogVisible = true;
      console.log(this.tagsList);
    },
    close() {
      this.multipleSelection = [];
      this.dialogVisible = false;
    },
    handleSelectionChange(val) {
      this.multipleSelection = val;
    },
    deleteLabel() {
      if (this.multipleSelection.length > 0) {
        const delArr = this.multipleSelection.map(item => item.name);
        const params = {
          tags_name: delArr.join(','),
          force: 'False'
        };
        ManualAnnotationService.deleteTag(this.space.id, this.annotationId, params).then((res) => {
          if (res.data) {
            this.$confirm('此标签其他图片正在使用，是否继续删除？', '删除标签', {
              confirmButtonText: '确定',
              cancelButtonText: '取消',
              type: 'warning',
              closeOnClickModal: false
            }).then(() => {
              const paramsSub = {
                tags_name: delArr.join(','),
                force: 'True'
              };
              ManualAnnotationService.deleteTag(this.space.id, this.annotationId, paramsSub).then(() => {
                this.$emit('toGetTaskTagsList');
                this.close();
              });
            }).catch(() => {
              console.log('取消');
            });
          } else {
            this.$emit('toGetTaskTagsList');
            this.close();
          }
        });
      } else {
        this.$message({
          showClose: true,
          message: '请选择需要删除的标签',
          type: 'warning'
        });
      }
    },
  },
};
</script>

<style lang="scss">
.label-input {
  width: 520px !important;
}
</style>
