/*
 * @Author: gezuxia
 * @Descripttion:
 * @Date: 2020-03-23 14:46:59
 * @LastEditors: gezuxia
 * @LastEditTime: 2020-11-12 16:29:05
 */

export default {
  required: 'required',
  path: 'path invalid',
  mountedPath: 'path is mounted',
  volumeMounted: 'volume {name} is mounted',
  keyValue: {
    containsIllegalCharacters: 'Please enter a valid key or value.',
    keyCannotBeEmpty: 'key cannot be empty',
    valueCannotBeEmpty: 'value cannot be empty',
    keysCannotBeDuplicated: 'Please enter the unique key.',
    valuesCannotBeDuplicated: 'Please enter the unique value.',
    deploymentLabelRule: 'Beginning and ending with big, small letters, numbers, others can be large, small alphanumeric" - "‘, ‘_’,',
    podLabelRule: 'Beginning and ending with big, small letters, numbers, others can be large, small alphanumeric" - "‘, ‘_’,',
    formatError: 'format error',
    argumentError: 'argument error',
    others: 'others error'
  },
  errorEmpty: 'Not allowed to be empty',
  errorEffectiveCharacter: `Not effective character`,
  errorEffectiveName: `Not effective name`,
  errorNameRepeat: 'The name is repeat',
  checkCommonPlusName: `English,Nuber, '_'，must start and end in English or Number`,
  length: {
    errorSmallLength: 'length in the range 1-30',
    errorBigLength: 'length in the range 1-200'
  },
  checkPureNumber: {
    errorFormat: `cannot pure numbers`
  },
  checkServiceName: {
    errorFormat: `start with lowercase letters/Number, consists of lowercase letters, numbers,'.', '-', cannot be a pure number and '.','-' or'.' cannot be used consecutively`
  },
  checkTmpVariableName: {
    errorFormat: `start with lowercase letters, consists of lowercase letters, numbers,'.', '-', and'.','-' or'.' cannot be used consecutively`
  },
  checkPort: {
    errorFormat: 'Please enter a number greater than 0',
    errorRange: 'Please enter a port in the range 1-65535'
  },
  checkDomain: {
    errorHostFormat: `Contains only lowercase, "-" and ""; It has to end with a letter`,
    errorFormat: 'Please enter the correct ingress'
  },
  checkEnvironmentKey: {
    errorFormat: `English, Number,'-','_', '.', can not start with a Number`
  },
  checkAppServeName: {
    errorFormat: `English, Number,'-'、'_', must start with English`
  },
  checkPlusName: {
    errorFormat: `English, Number,'-'`
  },
  checkSubPath: {
    errorFormat: `English, Number, '-', '_', '.'`
  },
  checkIntegerNumber: {
    errorFormat: `Please enter a positive integer greater than or equal to 0`
  },
  checkIsAllEmpty: {
    errorFormat: `No allowed to be empty`
  },
  checkCPU: {
    errorFormat: `Please enter a positive integer, or a positive decimal with a maximum length of two decimal places && mininum value is 0.1`
  },
  checkPositiveNumber: {
    errorFormat: `Please enter a positive integer`
  },
  checkPath: {
    errorFormat: `Start with '/' and no empty`
  },
  checkURL: {
    errorFormat: `Please enter the correct URL`
  },
  checkFileName: {
    errorEmpty: 'No allowed to be empty',
    errorFileEmptyTail: 'No spaces are allowed directly after the folder',
    errorNameFormat: 'he name does not allow input // multi-slash',
    errorNameFormatCharacters: 'The name does not allow you to enter the following special characters "/: <> \ *? |',
    errorNameFormatTail1: `The name not allowed to end with '.'`,
    errorNameFormatTail2: `The name not allowed to end with '/'`
  },
  checkAppName: {
    errorFormat: `English, Number,'-'，must start with English or Number`
  },
  checkName: {
    errorFormat: `No spaces are allowed to start and end, only one space in the middle`
  },
  checkNormalName: {
    errorFormat: `English, Number, must start with English`
  },
  checkPhone: {
    errorEmpty: `Not allowed to be empty`,
    errorFormat: `please enter a valid telephone number`
  },
  checkStatus: {
    errorNoStart: `No Start`,
    errorPending: `Pending`,
    errorRunning: 'Running',
    errorSuccess: 'Success',
    errorFailure: 'Failure',
    errorDefault: 'No Start'
  },
  idRepeat: 'ID reepeat',
  variableAppName: 'APP-NAME is the system variable',
  containerPathRepeat: 'The path has been mounted under the same type and configuration source',
  keyRepeat: 'The key must be unique',
  valueRepeat: 'The value must be unique',
  livenessTimeError: 'The time of Liveness is error',
  livenessCommandError: 'The command of Liveness is error',
  livenessURLError: 'The path of Liveness is error',
  livenessPortError: 'The port of liveness is error',
  timeFormatError0: 'Please input a positive integer number greater than 0',
  timeFormatError1: 'Please input a positive integer number greater than 1',
  pathFormatError: 'Please input a correct path',
  portRepeat: 'the port already exists,please re-enter',
  nameRepeat0: 'the name already exists',
  nameRepeat: `the name already exists,please re-enter`,
  domainNameRepeat: 'the name already exists,please re-enter',
  imagespaceEnoughLimit: 'the amounts of imagesapce has reached the max limit',
  uploadYmlError: 'only supported yaml format files,please upload again!',
  aliasEmpty: 'alias is requried',
  aliasLengthLimit: `start with English or Chinese，number、'.'、'_'、'-'、':', and length limit is 2 - 128`
}
