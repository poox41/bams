import _noop from "lodash/noop";
import hijackDynamicAppend from './dynamicHeadAppend';
import hijackHistoryListener from './historyListener';
import hijackTimer from './timer';
import hijackWindowListener from './windowListener';
export function hijackAtMounting(appName, proxy) {
  return [hijackTimer(), hijackWindowListener(), hijackHistoryListener(), hijackDynamicAppend(appName, proxy)];
}
export function hijackAtBootstrapping(appName, proxy) {
  return [process.env.NODE_ENV === 'development' ? hijackDynamicAppend(appName, proxy) : function () {
    return function () {
      return _noop;
    };
  }];
}