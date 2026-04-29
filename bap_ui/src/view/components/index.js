/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-15 11:31:59
 * @LastEditors: liyumeng
 * @LastEditTime: 2021-12-22 09:47:39
 */
import { forEach, kebabCase } from 'lodash';

// page
import Footer from './footer.vue';
import Header from './header.vue';
import Aside from './aside.vue';
import Breadcrumb from './breadcrumb.vue';

// charts
import ColorCard from './charts/color-gauge-card.vue';
import LineChartCard from './charts/line-chart-card.vue';
import MultiLineChartCard from './charts/multi-line-chart-card.vue';
import TextGaugeCard from './charts/text-gauge-card.vue';

// echarts
import DoubleYAxis from './echarts/double-y-axis.vue';
import LineChart from './echarts/line-chart.vue';

// loading
// import CircleLoading from './loading/circles.vue';
import LotusLoading from './loading/lotus.vue';
// import StackLoading from './loading/stack.vue';
// import BounceLoading from './loading/three-bounce.vue';

const components = {
  ColorCard,
  LineChartCard,
  MultiLineChartCard,
  TextGaugeCard,
  Footer,
  Header,
  Aside,
  DoubleYAxis,
  LineChart,
  // CircleLoading,
  LotusLoading,
  // StackLoading,
  // BounceLoading,
  Breadcrumb,
};

function install(Vue) {
  const APP_PREFIX = 'dx-';
  forEach(components, (c, key) => {
    const name = typeof c === 'function' ? key : c.name;
    if (name) {
      const componentName = `${APP_PREFIX}${kebabCase(name)}`;
      Vue.component(componentName, c);
    } else {
      console.log(`${key} has been deleted`);
    }
  });
}

export default {
  install,
};
