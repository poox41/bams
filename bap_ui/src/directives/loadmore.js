/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-03-24 10:13:39
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-25 10:39:38
 */
export default {
  bind(el, binding) {
    const selectWrap = el.querySelector('.el-table__body-wrapper');
    let scrollTopD = 0;
    selectWrap.addEventListener('scroll', () => {
      const sign = 0;
      const scrollDistance = this.scrollHeight - this.scrollTop - this.clientHeight;
      if (scrollDistance <= sign && scrollTopD - this.scrollTop !== 0 && this.scrollTop !== 0) {
        binding.value();
      }
      scrollTopD = this.scrollTop;
    });
  }
};
