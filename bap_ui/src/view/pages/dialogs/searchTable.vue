<template>
  <div class="drops" ref="drops">
    <div v-show="show" class="drop-options" ref="drop" :style="styles">
      <pl-table v-if="show" ref="plTable" :data="list" :maxHeight="height" selectTrClass="selectTr" :row-height="47" header-drag-style :dataChangesScrollTop="false" @table-body-scroll="tableBodyScroll" fixedColumnsRoll inverse-current-row use-virtual @row-click="choose" header-row-class-name="rowHeightHead" header-cell-class-name="headCell" rowClassName="rowHeight" v-loadmore="loadmoreScroll" :excess-rows="3" :style="{ width: '100%' }" class="actcolumn">
        <pl-table-column v-for="item in col" :width="item.width" :key="item.value" :prop="item.value" :label="item.label" align="center" show-overflow-tooltip>
          <template slot-scope="scope"><span v-text="scope.row[item.value] || '-'"></span> </template>
        </pl-table-column>
        <div v-if="load" slot="empty"></div>
      </pl-table>
    </div>
    <el-form @submit.native.prevent :disabled="disabled">
      <el-input @input="input" :value="values" @focus="focus" :placeholder="config.placeholder" ref="input" :name="config.name" class="searchIpt" @blur="blur" @submit.native.prevent :disabled="disabled"><i v-if="config.searchIcon" slot="suffix" class="el-input__icon el-icon-search"></i></el-input>
    </el-form>
  </div>
</template>
<script>
import { Input as elInput, Loading, Form as elForm } from 'element-ui';
import { PlTable, PlTableColumn } from 'pl-table';
import { get } from 'vuex-pathify';

import ModelRepository from '@/services/model-repository.service'; // eslint-disable-line
// import debounce from '@/utils/debounce';

export default {
  name: 'dropOptions',
  components: {
    elInput, PlTable, PlTableColumn, elForm
  },
  props: { config: Object },
  data() {
    return {
      top: 0,
      opt: {},
      height: 329,
      show: false,
      currentPage: 1,
      list: [],
      load: null,
      values: '',
      currentSelect: 0,
      inputWidth: 0,
      isOver: false,
      curTime: 0,
      lastTime: 0,
      isScan: false,
      bottom: 0,
      h: 0
    };
  },
  created() {
    this.values = this.config.value || '';
  },
  mounted() {
    const { top } = this.$el.getBoundingClientRect();
    this.bottom = document.body.clientHeight - top;
  },
  computed: {
    ...get('space/*'),
    col() {
      return this.config.column || [];
    },
    disabled() {
      if (this.config.dis) {
        return this.config.dis;
      }
      return this.isReturn;

    },
    width: {
      get() {
        return this.config.inputWidth || 0;
      },
      set(v) {
        this.inputWidth = v;
      }
    },
    styles() {
      return Object.assign({}, this.widths, this.direction);
    },
    widths() {
      return this.config.width ? { width: this.config.width } : {};
    },
    direction() {
      const { bottom } = this;
      return this.config.direction === 'top' ? { bottom } : {};
    },
  },
  methods: {
    setHeadClass() {
      const head = document.querySelectorAll('.headCell .cell');
      head.forEach((item) => {
        item.classList.add('dropHead');
      });
    },
    loadClose() {
      if (this.load) {
        this.load.close();
        this.load = null;
      }
    },
    async input(val) {
      this.values = val;
      this.currentPage = 1;
      this.currentSelect = 0;
      this.fetchData();
      if (!val) {
        this.$emit('done');
      }
      this.$emit('input');
    },
    // keyup(e) {
    //   switch (e.keyCode) {

    //     case 13:
    //       this.$nextTick(() => {
    //         this.choose(this.list[this.currentSelect]);

    //       });

    //     default:

    //   }
    // },
    setValue(v) {
      this.values = v;
    },
    blur() {
      window.focus = false;
      // this.reset();
      // !this.show && this.config.inputWidth && (this.width = this.config.inputWidth);
    },
    // hover(row) {
    //   const i = this.list.findIndex(item => item === row);
    //   this.currentSelect = i;
    //   this.$nextTick(() => {
    //     this.$refs.plTable && this.$refs.plTable.setCurrentRow(this.list[this.currentSelect]);
    //   });
    // },
    tableBodyScroll({ scrollTop }) {
      this.top = scrollTop;
    },
    async fetchData() {
      // if (this.values) {
      // this.show = true;
      this.isOver = false;
      this.list = [];
      await this.toload();
      // } else {
      //   // this.show = false;
      //   this.list = [];
      // }
    },
    clickOther(e) {
      e.stopPropagation();
      const { name, className } = e.target;
      const headClass = ['dropHead', 'rowHeightHead', 'headCell'];
      const bol = headClass.some(i => className.includes(i));
      if (name === this.config.name && this.show) {
        console.log(1);
      } else if (!bol && this.show) {
        this.reset();
        this.$emit('done');
        this.$nextTick(() => {
          this.loadClose();
        });
        // this.config.inputWidth && (this.width = this.config.inputWidth);
      }
    },
    choose(row) {
      this.isScan = false;
      if (row) {
        const { label } = this.config;
        this.reset();
        this.opt = row;
        this.values = row[label];
        this.$emit('done', row);
      }
    },
    reset() {
      this.show = false;
      this.list = [];
      this.values = '';
      this.currentPage = 1;
      this.loadClose();
      this.top = 0;
      this.currentSelect = 0;
    },
    async toload() {
      this.loadClose();
      this.load = Loading.service({ target: this.$refs.drop });
      const { result } = this.config;
      let r;
      try {
        console.log(this.config.dao);
        if (this.config.dao === 'modal') {
          const data = {
            limit: 10,
            page: this.currentPage,
            q: this.values
          };
          const temp = await ModelRepository.getModelList(this.space.id, data);
          r = temp.data;
          // r = await this.config.dao(this.values, this.currentPage);
        }

        console.log(r, 222);
        this.loadClose();
      } catch (err) {
        this.isOver = true;
        this.loadClose();
        return;
      }


      const tmp = result ? r[result] : r;
      console.log(result, 82828);
      if (tmp.length) {
        this.list.push(...tmp);
      } else {
        this.isOver = true;
      }


    },
    async loadmoreScroll() {
      const { pagination } = this.config;
      if (!pagination) {
        return;
      }
      console.log(this.isOver, 777);
      this.currentPage = this.currentPage + 1;
      if (!this.isOver) {
        await this.toload();
        this.$nextTick(() => {
          console.log(this.currentSelect, 12121);
          // this.$refs.plTable && this.$refs.plTable.pagingScrollTopLeft(47 * (this.currentSelect - 5));
          // this.$refs.plTable && this.$refs.plTable.setCurrentRow(this.list[this.currentSelect]);
        });
      }
    },
    focus() {
      this.show = true;
      this.input('');
      window.addEventListener('click', this.clickOther);
      // window.addEventListener('keydown', this.keyup);
      this.$refs.input.select();
      this.width += this.config.scale;
    },
    // request: debounce('fetchData', 500)
  }
};
</script>
<style scoped lang="scss">
.drops {
  .searchIpt {
    max-width: 100%;
    transition: width 0.5s;
  }
  .drop-options {
    // width: 472px;
    box-shadow: 0px 0px 5px #c9d4f1;
    max-height: 329px;
    position: fixed;
    z-index: 99;
    margin-top: 3.8rem;
    .rowHeight,
    .rowHeightHead {
      height: 46px;
      font-size: 1.4rem;
      .cell {
        white-space: nowrap;
        padding: 5px;
      }
    }
    /deep/ .el-table th,
    /deep/ .el-table td {
      padding: 0;
    }
    .el-table__virtual-wrapper {
      width: 100% !important;
      & > div {
        overflow-x: overlay;
      }
    }
    .el-table--border td {
      border-right: none;
    }
    .el-table--border th {
      border-color: #d8e2fb;
    }
  }

  .el-input__icon {
    display: flex;
    align-items: center;
    color: #b3cafe;
  }
}
</style>
