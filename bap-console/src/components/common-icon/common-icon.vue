<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-02-10 13:31:01
 * @LastEditors  : mayako
 * @LastEditTime : 2020-02-13 16:49:01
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
      vnodes.push(<svg-icon icon-class={icon} />)
    }

    if (title) {
      vnodes.push(<span slot='title'>{(title)}</span>)
    }
    return vnodes
  }
}
</script>
