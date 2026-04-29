package main

import (
	"context"
	"dap-scheduler/config"
	_ "dap-scheduler/docs"
	"dap-scheduler/internal/crontask"
	"dap-scheduler/internal/global"
	"dap-scheduler/internal/router"
	"dap-scheduler/pkg/shutdown"
	"net/http"
	"time"

	"go.uber.org/zap"
)

// @title 任务调度服务
// @version 2.0
// @description

// @contact.name
// @contact.url
// @contact.email

// @license.name MIT
// @license.url https://github.com/daocloud/dap-base/blob/master/LICENSE

// @securityDefinitions.apikey  LoginToken
// @in                          header
// @name                        token

// @BasePath /

func main() {
	// 初始化 access logger
	accessLogger := global.Logger

	defer func() {
		_ = accessLogger.Sync()
	}()

	// 初始化 HTTP 服务
	s, err := router.NewHTTPServer(accessLogger)
	if err != nil {
		panic(err)
	}

	server := &http.Server{
		Addr:    config.ProjectPort,
		Handler: s.Mux,
	}

	go func() {
		if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			accessLogger.Fatal("http server startup err", zap.Error(err))
		}
	}()

	// 定时任务
	c, err := crontask.CronInit()
	if err != nil {
		panic(err)
	}

	// 优雅关闭
	shutdown.NewHook().Close(
		// 关闭定时任务
		func() {
			ctxTime, cancel := context.WithTimeout(context.Background(), time.Second*10)
			defer cancel()
			ctx := c.Stop()
			select {
			case <-ctx.Done():
				accessLogger.Info("cron task stop successfully")
				return
			case <-ctxTime.Done():
				accessLogger.Warn("timeout for cron stop")
				return
			}
		},

		// 关闭 http server
		func() {
			ctx, cancel := context.WithTimeout(context.Background(), time.Second*10)
			defer cancel()

			if err := server.Shutdown(ctx); err != nil {
				accessLogger.Error("server shutdown err", zap.Error(err))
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
