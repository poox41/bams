package router

import (
	"github.com/daocloud/dap-base/internal/api/admin"
)

func setApiRouter(r *resource) {
	// admin
	adminHandler := admin.New(r.logger, r.db)

	// 需要签名验证、登录验证，无需 RBAC 权限验证
	notRBAC := r.mux.Group("/api")
	{
		notRBAC.GET("/admin", adminHandler.List())
	}
}
