/**
 * @author Kuitos
 * @since 2019-02-19
 */
import { getMountedApps, navigateToUrl } from 'single-spa';
var firstMountLogLabel = '[qiankun]: first app mounted';

if (process.env.NODE_ENV === 'development') {
  console.time(firstMountLogLabel);
}

export function setDefaultMountApp(defaultAppLink) {
  window.addEventListener('single-spa:no-app-change', function () {
    var mountedApps = getMountedApps();

    if (!mountedApps.length) {
      navigateToUrl(defaultAppLink);
    }
  }, {
    once: true
  });
}
export function runDefaultMountEffects(defaultAppLink) {
  console.warn('runDefaultMountEffects will be removed in next version, please use setDefaultMountApp instead!');
  setDefaultMountApp(defaultAppLink);
}
export function runAfterFirstMounted(effect) {
  window.addEventListener('single-spa:first-mount', function () {
    if (process.env.NODE_ENV === 'development') {
      console.timeEnd(firstMountLogLabel);
    }

    effect();
  }, {
    once: true
  });
}