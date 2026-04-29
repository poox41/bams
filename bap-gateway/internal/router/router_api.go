package router

import (
	"github.com/daocloud/dap-gateway/internal/api/discovery"
)

func setApiRouter(r *resource) {
	// 服务发现
	adminHandler := discovery.New(r.logger, r.db, r.ser)

	// 需要签名验证、登录验证，无需 RBAC 权限验证
	notRBAC := r.mux.Group("/api")
	{
		notRBAC.GET("/discovery", adminHandler.List())
	}
}
