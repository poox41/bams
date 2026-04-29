<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-08-21 16:01:02
 * @LastEditors: mayako
 * @LastEditTime: 2019-12-12 18:46:27
 -->
<script>
import Select from '@/business/tmp/select'
export default {
  name: 'SelectA',
  extends: Select,
  methods: {
    getList () {
      return new Promise((resolve, reject) => {
        resolve([{
          name: '测试',
          value: 1
        }, {
          name: '32阿斯顿撒打算1',
          value: 2
        }])
      })
    }
  }
}
</script>

<style>
</style>
