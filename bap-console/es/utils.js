import _snakeCase from "lodash/snakeCase";

/**
 * @author Kuitos
 * @since 2019-05-15
 */
import { __awaiter, __generator } from "tslib";
export function sleep(ms) {
  return __awaiter(this, void 0, void 0, function () {
    return __generator(this, function (_a) {
      return [2
      /*return*/
      , new Promise(function (resolve) {
        return setTimeout(resolve, ms);
      })];
    });
  });
}
export function isConstructable(fn) {
  var constructableFunctionRegex = /^function\b\s[A-Z].*/;
  var classRegex = /^class\b/; // 有 prototype 并且 prototype 上有定义一系列非 constructor 属性，则可以认为是一个构造函数

  return fn.prototype && Object.getOwnPropertyNames(fn.prototype).filter(function (k) {
    return k !== 'constructor';
  }).length || constructableFunctionRegex.test(fn.toString()) || classRegex.test(fn.toString());
}
export function getDefaultTplWrapper(appName) {
  return function (tpl) {
    return "<div id=\"" + getWrapperId(appName) + "\">" + tpl + "</div>";
  };
}
export function getWrapperId(appName) {
  return "__qiankun_subapp_wrapper_for_" + _snakeCase(appName) + "__";
}