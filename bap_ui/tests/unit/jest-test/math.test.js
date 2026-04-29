import { add, minus, multi} from './math'

test('测试加法 2 + 9', () => {
  expect(add(2, 9)).toBe(11)
})

test('测试减法 2 - 9', () => {
  expect(minus(2, 9)).toBe(-7)
})

test('测试乘法 2 * 9', () => {
  expect(multi(2, 9)).toBe(18)
})
