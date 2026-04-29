/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-09-03 16:37:51
 * @LastEditors: zj.wang
 * @LastEditTime: 2019-11-05 17:07:20
 */
module.exports = {
  moduleFileExtensions: ['js', 'jsx', 'json', 'vue'],
  transform: {
    '^.+\\.vue$': 'vue-jest',
    '.+\\.(css|styl|less|sass|scss|svg|png|jpg|ttf|woff|woff2)$':
      'jest-transform-stub',
    '^.+\\.jsx?$': 'babel-jest',
    '^.+\\.js$': '<rootDir>/node_modules/babel-jest'
  },
  moduleNameMapper: {
    '^@/(.*)$': '<rootDir>/src/$1'
  },
  snapshotSerializers: ['jest-serializer-vue'],
  testMatch: [
    '**/tests/unit/**/*.spec.(js|jsx|ts|tsx)|**/__tests__/*.(js|jsx|ts|tsx)'
  ],
  collectCoverage: true,
  collectCoverageFrom: [
    'src/utils/**/*.{js,vue}',
    'src/factory/**/*.{js,vue}',
    '!src/utils/auth.js',
    '!src/utils/request.js',
    '!src/utils/config.js',
    '!src/utils/ws.js',
    '!src/utils/scroll-to.js',
    '!src/utils/permission.js',
    '!src/utils/notice-task.js',
    '!src/utils/clipboard.js',
    '!src/utils/open-window.js',
    '!src/utils/bus.js',
    '!src/utils/confirm.js',
    '!src/utils/error-log.js',
    '!src/utils/get-page-title.js'
  ],
  coverageDirectory: '<rootDir>/tests/unit/coverage',
  // 'collectCoverage': true,
  coverageReporters: ['lcov', 'text-summary'],
  testURL: 'http://localhost/'
}
