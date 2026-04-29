/*
 * @Description: 
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2021-11-11 14:27:14
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-01-12 17:20:39
 */
// https://eslint.org/docs/user-guide/configuring
module.exports = {
  root: true,

  env: {
    browser: true,
  },

  extends: [
    // https://github.com/vuejs/eslint-plugin-vue#priority-a-essential-error-prevention
    // consider switching to `plugin:vue/strongly-recommended` or `plugin:vue/recommended` for stricter rules.
    'plugin:vue/essential',
    // https://github.com/standard/standard/blob/master/docs/RULES-en.md
    '@vue/airbnb',
  ],

  // add your custom rules here
  rules: {
    'linebreak-style': ["off", "windows"],
    // allow async-await
    'generator-star-spacing': 'off',
    // 行的长度
    "max-len": ["error", 500],
    // 禁用var，用let和const代替
    "no-var": 'off',
    "no-console": 'off',
    // 禁止使用+连接字符串
    // "pprefer-template": 'off',
    // 缩进风格
    indent: 'off',
    // 允许 async-await
    'generator-star-spacing': 'off',
    // 允许使用tab
    "no-tabs": "off",
    // 强制对象字面量缩写语法
    "object-shorthand": 0,
    // 语句强制分号结尾
    semi: ["error", "always"],
    // 字符串双引号->单引号
    // "quotes": ["error", "backtick", { "avoidEscape": true }],
    quotes: 'off',
    // 函数调用时 函数名与()之间不能有空格
    "no-spaced-func": 2,
    // 空行最多不能超过2行
    "no-multiple-empty-lines": [1, { max: 2 }],
    // 块语句内行首行尾是否要空行
    "padded-blocks": 'off',
    // 函数定义时括号前面要不要有空格
    "space-before-function-paren": ["error", "never"],
    // 检查变量名是否驼峰命名 - 不检查
    camelcase: "off",
    // 禁止使用嵌套的三元表达式
    "no-nested-ternary": "off",
    // "space-before-function-paren": 'off',
    'no-unused-expressions': 0,
    // 数组和对象键值对最后一个逗号， never参数：不能带末尾的逗号, always参数：必须带末尾的逗号，
    // always-multiline：多行模式必须带逗号，单行模式不能带逗号
    "comma-dangle": 'off',
    // allow debugger during development
    'no-debugger': process.env.NODE_ENV === 'production' ? 'error' : 'off',
    // 'no-console': process.env.NODE_ENV === 'production' ? 'error' : 'off',
  },

  overrides: [
    {
      files: [
        '**/__tests__/*.{j,t}s?(x)',
        '**/tests/unit/**/*.spec.{j,t}s?(x)'
      ],
      env: {
        jest: true
      }
    }
  ]
};
