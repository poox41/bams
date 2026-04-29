<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-10 13:31:01
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-08-18 10:59:01
 -->
<script>
export default {
  name: 'MenuItem',
  functional: true,
  props: {
    icon: {
      type: String,
      default: ''
    },
    title: {
      type: String,
      default: ''
    }
  },
  render(h, context) {
    const { icon, title } = context.props
    const vnodes = []

    if (icon) {
      vnodes.push(<i class={icon} style={{ marginRight: '5px' }}></i>)
    }

    if (title) {
      vnodes.push(<span slot='title'>{(title)}</span>)
    }
    return vnodes
  }
}
</script>
