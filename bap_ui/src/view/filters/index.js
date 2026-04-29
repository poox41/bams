import { snakeCase, forEach } from 'lodash';

// fitlers
import datasetType from './dataset-type';
import initials from './initials.filter';
import unixDate from './unix-date';
import trainStatus from './train-status.filter';
import workbenchStatus from './workbench-status.filter';
import servingStatus from './serving-status.filter';
// eslint-disable-next-line
import * as commenFilters from './commen.filter.js';

const filters = {
  datasetType,
  initials,
  unixDate,
  trainStatus,
  workbenchStatus,
  servingStatus,
  commenFilters,
};

function install(Vue) {
  forEach(filters, (filterN, key) => {
    // 修改之前的单独引入问题
    if (key === 'commenFilters') {
      Object.keys(filterN).forEach((keyAlign) => {
        Vue.filter(snakeCase(keyAlign), filterN[keyAlign]);
      });
    } else {
      Vue.filter(snakeCase(key), filterN);
    }
  });
}

export default {
  install,
};
