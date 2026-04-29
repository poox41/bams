package main

import (
	"context"
	"fmt"
	"net/http"
	"time"

	"github.com/daocloud/dap-gateway/configs"
	"github.com/daocloud/dap-gateway/internal/pkg/svcdiscovery"
	"github.com/daocloud/dap-gateway/internal/router"
	_ "github.com/daocloud/dap-gateway/internal/utils"
	"github.com/daocloud/dap-gateway/pkg/env"
	"github.com/daocloud/dap-gateway/pkg/logger"
	"github.com/daocloud/dap-gateway/pkg/shutdown"
	"github.com/daocloud/dap-gateway/pkg/timeutil"

	"go.uber.org/zap"
)

// @title swagger 接口文档
// @version 2.0
// @description

// @contact.name
// @contact.url
// @contact.email

// @license.name MIT
// @license.url https://github.com/daocloud/dap-gateway/blob/master/LICENSE

// @securityDefinitions.apikey  LoginToken
// @in                          header
// @name                        token

// @BasePath /
func main() {
	// 初始化 access logger
	accessLogger, err := logger.NewJSONLogger(
		logger.WithField("domain", fmt.Sprintf("%s[%s]", configs.ProjectName, env.Active().Value())),
		logger.WithTimeLayout(timeutil.CSTLayout),
	)
	if err != nil {
		panic(err)
	}

	defer func() {
		_ = accessLogger.Sync()
	}()

	// 修改nginx配置

	// 初始化服务发现组件
	ser := svcdiscovery.NewServiceDiscovery(accessLogger, []string{configs.Get().EtcdURL})

	// 初始化 HTTP 服务
	s, err := router.NewHTTPServer(accessLogger, ser)
	if err != nil {
		panic(err)
	}

	server := &http.Server{
		Addr:    configs.ProjectPort,
		Handler: s.Mux,
	}

	go func() {
		if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			accessLogger.Fatal("http server startup err", zap.Error(err))
		}
	}()

	// 优雅关闭
	shutdown.NewHook().Close(
		// 关闭 http server
		func() {
			ctx, cancel := context.WithTimeout(context.Background(), time.Second*10)
			defer cancel()

			if err := server.Shutdown(ctx); err != nil {
				accessLogger.Error("server shutdown err", zap.Error(err))
			}
		},

		// 关闭etcd
		func() {
			if err := ser.Close(); err != nil {
				accessLogger.Error("etcd shutdown err", zap.Error(err))
			}
		},

		// 关闭 db
		func() {
			if s.Db != nil {
				if err := s.Db.DbWClose(); err != nil {
					accessLogger.Error("dbw close err", zap.Error(err))
				}

				if err := s.Db.DbRClose(); err != nil {
					accessLogger.Error("dbr close err", zap.Error(err))
				}
			}
		},
	)
}
