package global

import (
	"dap-scheduler/config"
	"dap-scheduler/pkg/env"
	"dap-scheduler/pkg/logger"
	"dap-scheduler/pkg/timeutil"
	"fmt"

	"go.uber.org/zap"
)

var (
	Logger *zap.Logger
)

func init() {
	accessLogger, err := logger.NewJSONLogger(
		logger.WithField("domain", fmt.Sprintf("%s[%s]", config.ProjectName, env.Active().Value())),
		logger.WithTimeLayout(timeutil.CSTLayout),
	)
	if err != nil {
		panic(err)
	}
	Logger = accessLogger
}
