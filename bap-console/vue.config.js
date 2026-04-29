'use strict'

const path = require('path')
const setting = require('./settings.js')
const AutoImportMaster = require('babel-plugin-auto-import-externals-master')

function resolve(dir) {
  return path.join(__dirname, dir)
}

const name = 'main' // page title

// If your port is set to 80,
// use administrator privileges to execute the command line.
// For example, Mac: sudo npm run
// You can change the port by the following method:
// port = 8599 npm run dev OR npm run dev --port = 8599
const port = process.env.port || process.env.npm_config_port || 8800 // dev port

// All configuration item explanations can be find in https://cli.vuejs.org/config/
module.exports = {

  /**
   * You will need to set publicPath if you plan to deploy your site under a sub path,
   * for example GitHub Pages. If you plan to deploy your site to https://foo.github.io/bar/,
   * then publicPath should be set to "/bar/".
   * In most cases please use '/' !!!
   * Detail: https://cli.vuejs.org/config/#publicpath
   */
  publicPath: '/',
  outputDir: 'dist',
  assetsDir: 'static',
  lintOnSave: process.env.NODE_ENV === 'development',
  productionSourceMap: true,
  devServer: {
    port: port,
    open: true,
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Headers': '*'
    },
    overlay: {
      warnings: false,
      errors: true
    },
    proxy: {
      // '/v1': {
      //   target: 'http://10.50.120.5:38449', // 开发环境
      //   changeOrigin: true
      // },
      '/v1': {
        target: 'http://10.70.12.11:30772', // 测试环境
        changeOrigin: true
      },
      // '/v1': {
      //   target: 'http://10.70.4.15:8000', // 测试环境
      //   changeOrigin: true
      // },
    }
    // before: require('./mock/mock-server.js')
  },
  configureWebpack: {
    // provide the app's title in webpack's name field, so that
    // it can be accessed in index.html to inject the correct title.
    name: name,
    resolve: {
      alias: {
        '@': resolve('src')
      }
    },
    output: {
      // 把子应用打包成 umd 库格式
      library: '[name]',
      filename: '[name].js',
      libraryTarget: 'umd'
    },
    plugins: [
      new AutoImportMaster({
        setting: setting
      })
      // new CopyWebpackPlugin([
      //   {
      //     from: resolve('public/system.js'),
      //     to: 'mod'
      //   },
      //   {
      //     from: resolve('public/es6-promise.auto.min.js'),
      //     to: 'mod'
      //   },
      //   {
      //     from: resolve('public/vue.min.js'),
      //     to: 'mod'
      //   },
      //   {
      //     from: resolve('public/vue-router.min.js'),
      //     to: 'mod'
      //   },
      //   {
      //     from: resolve('public/vuex.min.js'),
      //     to: 'mod'
      //   }
      // ])
    ]
  },
  css: {
    // modules: true,
    loaderOptions: {
      css: {
        // options here will be passed to css-loader
      },
      postcss: {
        plugins: [
          require('autoprefixer')(),
          require('postcss-import')(),
          require('postcss-aspect-ratio-mini')(),
          require('postcss-write-svg')({
            utf8: false
          }),
          require('cssnano')({
            preset: 'default'
          }),
          require('postcss-assets')(),
          require('postcss-preset-env')(),
          // require('postcss-bem')({ style: 'bem' }),
          require('postcss-nested')()
        ]
        // options here will be passed to postcss-loader
      }
    }
  },
  chainWebpack(config) {
    // set svg-sprite-loader
    config.module
      .rule('svg')
      .exclude.add(resolve('src/assets/svg-icons'))
      .end()
    config.module
      .rule('icons')
      .test(/\.svg$/)
      .include.add(resolve('src/assets/svg-icons'))
      .end()
      .use('svg-sprite-loader')
      .loader('svg-sprite-loader')
      .options({
        symbolId: 'icon-[name]'
      })
      .end()

    // set preserveWhitespace
    config
      // https://webpack.js.org/configuration/devtool/#development
      .when(process.env.NODE_ENV === 'development',
        config => config.devtool('cheap-source-map')
      )
  }
}
