package code

import (
	_ "embed"

	"dap-scheduler/config"
)

//go:embed code.go
var ByteCodeFile []byte

// Failure 错误时返回结构
type Failure struct {
	Code    int    `json:"code"` // 业务码
	Message string `json:"msg"`  // 描述信息
}

const (
	ServerError        = 10101
	TooManyRequests    = 10102
	ParamBindError     = 10103
	AuthorizationError = 10104
	UrlSignError       = 10105
	ResubmitError      = 10110
	HashIdsEncodeError = 10111
	HashIdsDecodeError = 10112
	RBACError          = 10113
	RedisConnectError  = 10114
	MySQLConnectError  = 10115
	WriteConfigError   = 10116
	SendEmailError     = 10117
	MySQLExecError     = 10118
	GoVersionError     = 10119
	SocketConnectError = 10120
	SocketSendError    = 10121

	TaskOperatorError = 20200
)

func Text(code int) string {
	lang := config.Get().Language.Local

	if lang == config.ZhCN {
		return zhCNText[code]
	}

	if lang == config.EnUS {
		return enUSText[code]
	}

	return zhCNText[code]
}
