/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2021-11-11 14:23:10
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-06-06 13:54:50
 */
const path = require('path');
const AutoImport = require('babel-plugin-auto-import-externals');
const setting = require('./setting.js');
// eslint-disable-next-line import/no-extraneous-dependencies
// const webpack = require('webpack');
// const defaultSettings = require('./src/setting.js'); // eslint-disable-line

function resolve(dir) {
  return path.join(__dirname, '', dir);
}
// const name = defaultSettings.title || '容器'; // page title
// webpack
module.exports = {
  // publicPath: '/',
  assetsDir: 'dapRes',
  // add config alias
  devServer: {
    disableHostCheck: true,
    host: 'localhost',
    port: 8082,
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Headers': '*'
    },
    open: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        pathRewrite: {
          '^/api': ''
        }
      },
      '/test': {
        // target: 'http://10.50.120.5:38449',
        target: 'http://153.35.82.15:30224',
        // target: 'http://10.70.12.11:8081',
        changeOrigin: true,
        pathRewrite: {
          '/test': ''
        }
      },
      '/dap-license': {
        target: 'http://14.103.139.131:40008',
        changeOrigin: true,
        pathRewrite: { '^/dap-license': '' }
      },
    }
  },
  configureWebpack: {
    // name: name,
    output: {
      // 把子应用打包成 umd 库格式
      libraryTarget: 'umd'
    },
    plugins: [
      // new webpack.ProvidePlugin({
      //   'window.Caman': 'Caman'
      // })
      new AutoImport({
        setting: setting
      })
    ]
  },
  chainWebpack: (config) => {
    const svgRule = config.module.rule('svg');

    svgRule.uses.clear();

    svgRule
      .include
      .add(resolve('src/assets')) // eslint-disable-line
      .end()
      .use('svg-sprite-loader')
      .loader('svg-sprite-loader')
      .options({
        symbolId: '[name]',
      });
    config.module
      .rule("fonts")
      .test(/.(ttf|otf|eot|woff|woff2)$/)
      .use("url-loader")
      .loader("url-loader")
      .tap((options) => {
          options = { // eslint-disable-line
            // limit: 10000,
            name: '/static/fonts/[name].[ext]',
          };
          return options;
      })
      .end();
  },
};
