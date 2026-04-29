/*
 * @Author: gezuxia
 * @Descripttion: i18n 通用校验
 * @Date: 2020-03-23 14:47:00
 * @LastEditors: gezuxia
 * @LastEditTime: 2020-11-12 16:28:40
 */

export default {
  required: '必填',
  path: '请输入正确的路径',
  mountedPath: '路径已被挂载',
  volumeMounted: '存储卷{name}已挂载',
  keyValue: {
    containsIllegalCharacters: '请输入有效的键或值',
    keyCannotBeEmpty: '键不能为空',
    valueCannotBeEmpty: '值不能为空',
    keysCannotBeDuplicated: '请输入唯一的键',
    valuesCannotBeDuplicated: '请输入唯一的值',
    deploymentLabelRule: '以大、小写字母，数字开头和结尾，其他可为大小字母数字‘-’‘_’’.‘',
    podLabelRule: '以大、小写字母，数字开头和结尾，其他可为大小字母数字‘-’‘_’’.‘',
    formatError: '格式错误',
    argumentError: '参数错误',
    others: '其他错误'
  },
  errorEmpty: '不可为空',
  errorEffectiveCharacter: `请输入有效的字符`,
  errorEffectiveName: `请输入有效的名称`,
  errorNameRepeat: '名称重复',
  checkCommonPlusName: `英文、数字、'_' 组成，必须英文或数字开头和结尾`,
  length: {
    errorSmallLength: '长度在 1 到 30 个字符',
    errorBigLength: '长度在 1 到 200 个字符'
  },
  checkPureNumber: {
    errorFormat: `不能为纯数字组成`
  },
  checkServiceName: {
    errorFormat: `小写字母/数字开头，由小写字母、数字、'.'、 '-'组成，不能为纯数字，且'.'和'-'或'.'不能连续使用`
  },
  checkTmpVariableName: {
    errorFormat: `小写字母开头，由小写字母、数字、'.'、 '-'组成，且'.'和'-'或'.'不能连续使用`
  },
  checkPort: {
    errorFormat: '请输入大于 0 的数字',
    errorRange: '请输入 1 - 65535 范围内的端口'
  },
  checkDomain: {
    errorHostFormat: `小写英文开头和结尾，可包含中线'-','.'`,
    errorFormat: '请输入正确的域名格式'
  },
  checkEnvironmentKey: {
    errorFormat: `英文和数字、'-'、'_', '.' 组合，且不能以数字开头`
  },
  checkAppServeName: {
    errorFormat: `英文和数字、'-'、'_'组合，且只能以英文开头`
  },
  checkPlusName: {
    errorFormat: `英文和数字、'-'组合`
  },
  checkSubPath: {
    errorFormat: `以字母、 数字或 '-', '_', '.' 组成`
  },
  checkIntegerNumber: {
    errorFormat: `请输入大于等于 0 的正整数`
  },
  checkIsAllEmpty: {
    errorFormat: `不能全为空格`
  },
  checkCPU: {
    // errorFormat: `请输入正整数或者正小数（精确到小数点后 1 位）` // 不限制0
    errorFormat: `请输入正整数或者正小数（精确到小数点后 1 位 且 最小值为 0.1）` // 限制0 最小值为0.1
  },
  checkPositiveNumber: {
    errorFormat: `请输入正整数（最小值为1）`
  },
  checkPath: {
    // errorFormat: `以 / 开头并由单词字符组成`
    errorFormat: `请填写绝对路径或相对路径`
  },
  checkURL: {
    errorFormat: `请输入正确的URL地址`
  },
  checkFileName: {
    errorEmpty: '不可为空',
    errorFileEmptyTail: '文件夹后不允许直接输入空格',
    errorNameFormat: '名称不允许输入//多斜线',
    errorNameFormatCharacters: '名称不允许输入以下特殊字符"/:<>\*?|',
    errorNameFormatTail1: '名称不允许以.结尾',
    errorNameFormatTail2: '名称不允许以/结尾'
  },
  checkAppName: {
    errorFormat: `格式是英文、数字，'-' 组合，且只能以英文数字开头`
  },
  checkName: {
    errorFormat: `格式是首尾不能空格，中间只能一个空格`
  },
  checkNormalName: {
    errorFormat: `格式是数字、英文字母组成，且只能以中英文开头`
  },
  checkPhone: {
    errorEmpty: `手机号不可为空`,
    errorFormat: `请输入有效的手机号码`
  },
  checkStatus: {
    errorNoStart: `未开始`,
    errorPending: `等待中`,
    errorRunning: '运行中',
    errorSuccess: '成功',
    errorFailure: '失败',
    errorDefault: '未开始'
  },
  idRepeat: 'ID 重复，请重新输入',
  variableAppName: 'APP-NAME 为系统默认变量',
  containerPathRepeat: '容器路径在相同类型和配置源下已被挂载',
  keyRepeat: '键不能重复',
  valueRepeat: '值不能重复',
  livenessTimeError: '存活检查的时间设置有误',
  livenessCommandError: '存活检查的命令设置有误',
  livenessURLError: '存活检查的请求路径为空',
  livenessPortError: '存活检查的连接端口范围有误',
  timeFormatError0: '请输入大于等于 0 的正整数',
  timeFormatError1: '请输入大于 0 的正整数',
  pathFormatError: '请输入正确的路径格式',
  portRepeat: '端口不能重复',
  nameRepeat0: '名称已存在',
  nameRepeat: `名称已存在，请重新输入`,
  domainNameRepeat: '域名已存在，请重新输入',
  imagespaceEnoughLimit: '镜像空间数量已达超过上限',
  uploadYmlError: '只支持的 yaml 格式的文件，请重新上传！',
  aliasEmpty: '请输入别名',
  aliasLengthLimit: `英文或中文开头，可包含数字、'.'、'_'、'-'、':', 且长度为2 - 128`

}
