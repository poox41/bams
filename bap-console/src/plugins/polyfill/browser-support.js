import { $noty } from '../noty'

/* eslint-disable */
var browserValid = false;

// 获取浏览器版本情况
function getBrowser() {
  const ua = navigator.userAgent;
  let M = ua.match(/(opera|chrome|safari|firefox|msie|trident(?=\/))\/?\s*(\d+)/i) || [];
  let tem;
  if (/trident/i.test(M[1])) {
    tem = /\brv[ :]+(\d+)/g.exec(ua) || [];
    return {
      name: 'IE',
      version: (tem[1] || ''),
    };
  }
  if (M[1] === 'Chrome') {
    tem = ua.match(/\bOPR|Edge\/(\d+)/);
    if (tem !== null) {
      return {
        name: 'Opera',
        version: tem[1],
      };
    }
  }
  M = M[2] ? [M[1], M[2]] : [navigator.appName, navigator.appVersion, '-?'];
  tem = ua.match(/version\/(\d+)/i);
  if (tem !== null) {
    M.splice(1, 1, tem[1]);
  }
  return {
    name: M[0],
    version: M[1],
  };
}

const browser = getBrowser();

// function loadPolyfill() {
//   const scriptElement = document.createElement('script');
//   scriptElement.async = false;
//   if (process.env.NODE_ENV === 'production') {
//     scriptElement.src = '/gui/js/polyfill.js';
//   } else {
//     scriptElement.src = '/polyfill.js';
//   }
//   document.head.appendChild(scriptElement);
// }

// loadPolyfill();

// 显示浏览器版本较低的提示
function showWarning() {
  switch (browser.name.toLowerCase()) {
    case 'chrome':
      if (browser.version <= 53) {
        // loadPolyfill();
        $noty.warning('你的浏览器版本较低，可能会导致显示异常。建议使用 Chrome 54 或以上版本的浏览器。');
      }
      break;
    case 'firefox':
      // loadPolyfill();
      if (browser.version <= 48) {
        $noty.warning('你的浏览器版本较低，可能会导致显示异常。建议使用 Firefox 49 或以上版本的浏览器。');
      }
      break;
    case 'ie':
      // loadPolyfill();
      $noty.warning('你正在使用 IE 浏览器，可能会导致显示异常。建议使用 Chrome 54 或以上版本 / Firefox 49 或以上版本的浏览器。');
      break;
    default:
      $noty.warning('你正在使用的浏览器可能会导致显示异常。建议使用 Chrome 54 或以上版本 / Firefox 49 或以上版本的浏览器。');
  }
}

// 检查浏览器版本情况，决定是否显示升级页面或升级提示
function ifShowOutdateBlock() {
  var outdatedBrowser = document.getElementById('outdated-browser');
  var uiView = document.getElementById('app');
  var loading = document.getElementById('init-loading');

  const browserName = browser.name.toLowerCase();
  const browserVersion = browser.version;
  // DCE 浏览器支持列表
  // Chrome >= 30; Firefox >= 28; IE >= 11
  // 低于这些的版本就显示升级页面
  const outDate = (browserName === 'chrome' && browserVersion < 30) ||
    (browserName === 'firefox' && browserVersion < 28) ||
    (browserName === 'ie' && browserVersion < 11);

  if (outDate) {
    outdatedBrowser.style.display = 'block';
    loading.remove();
    uiView.style.display = 'none';
  } else {
    outdatedBrowser.style.display = 'none';
    browserValid = true;
    showWarning();
  }
}

// DOMContentLoaded 先于 load
document.addEventListener('DOMContentLoaded', ifShowOutdateBlock);
