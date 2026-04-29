<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-17 16:23:42
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-01-18 17:18:18
-->
<template>
  <div class="costmanage_box">
    <!-- 用户列表 -->
    <div class="user_list">
      <div class="title">
        <div class="text">计费统计<span v-if="trainCount" class="gray"> · {{ trainCount }}</span></div>
        <div class="right_box">
          <a class="download_box" :href="PDFurl" download>导出PDF</a>
          <a class="download_box" :href="EXCELurl" download>导出EXCEL</a>
        </div>
      </div>
      <div class="table_list">
        <el-table
          :data="currentCostList"
          style="width: 100%">
          <el-table-column
            prop="owner_name"
            label="用户"
            sortable>
          </el-table-column>
          <el-table-column
            prop="train_name"
            label="训练名"
            sortable>
          </el-table-column>
          <el-table-column
            prop="cpu_time"
            label="CPU(时长)"
            sortable>
          </el-table-column>
          <el-table-column
            prop="gpu_time"
            label="GPU(时长)"
            sortable
            :formatter="timeFormat">
          </el-table-column>
          <el-table-column
            prop="unit_price"
            label="单价(gpu)/元"
            sortable>
          </el-table-column>
          <el-table-column
            prop="total_price"
            label="总价/元"
            sortable
            :formatter="totalPriceFormat">
          </el-table-column>
        </el-table>
      </div>
      <!-- 分页器 -->
      <div class="pagination">
        <el-pagination
          layout="prev, pager, next"
          :total="trainCount"
          :page-size="pageSize"
          :currentPage="currentPage"
          @current-change="handleCurrentChange">
        </el-pagination>
      </div>
    </div>
  </div>
</template>

<script src='./index.js'></script>

<style lang="scss">
@import './index.scss';
</style>
