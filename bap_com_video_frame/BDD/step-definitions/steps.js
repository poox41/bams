/*
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-12-16 15:06:35
 * @LastEditors: mayako
 * @LastEditTime: 2019-12-16 15:13:15
 */

// import { Given, Then, When } from 'cucumber'
// import { expect } from 'chai'
const {
  client
} = require('nightwatch-api')
const {
  Given,
  Then,
  When
} = require('cucumber')
const {
  expect
} = require('chai')

Given(/^当我打开daocloud$/, async () => {
  await client.url('https://www.daocloud.io/')
})

When(/^标题是 "(.*?)"$/, async (text) => {
  await client.assert.containsText('.jsx-2274214119.f3.f2-ns.fw4', text)
})

// When('点击注册', async () => {
//   await client.click('.link.white.bg-animate.hover-bg-gray.br-pill', () => {
//     client.assert.containsText('.title.ng-binding', '注册 DaoCloud 帐号')
//     expect(1).to.equal(1);
//   })
// });

Then('点击注册', async () => {
  await client.click('.link.white.bg-animate.hover-bg-gray.br-pill', () => {
    client.assert.containsText('.title.ng-binding', '注册 DaoCloud 帐号')
    expect(1).to.equal(1)
  })
})

When('输入用户名 {string}', async (text) => {
  await client.setValue('#tenant_name', text)
})

When('输入邮箱 {string}', async (text) => {
  await client.setValue('#email', text)
})

When('输入密码 {string}', async (text) => {
  await client.setValue('#password', text)
})
Then('提示密码不合格', async () => {
  await client.assert.containsText('.dao-popover-content.ng-binding', '密码中至少要包含一个英文字母')
})
Given(/^I open Google`s search page$/, async () => {
  await client.url('http://google.com')
})

Given(/^I open DuckDuckGo search page$/, async () => {
  await client.url('https://duckduckgo.com/')
})

Then(/^the title is "(.*?)"$/, async (text) => {
  await client.assert.CheckTitle(text)
})

Then(/^the Google search form exists$/, async () => {
  await client.assert.visible('input[name="q"]')
})

Then(/^the DuckDuckGo search form exists$/, async () => {
  await client.assert.visible('input[name="q"]')
})
