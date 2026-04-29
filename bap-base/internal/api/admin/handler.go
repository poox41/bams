package admin

import (
	"github.com/daocloud/dap-base/configs"
	"github.com/daocloud/dap-base/internal/pkg/core"
	"github.com/daocloud/dap-base/internal/service/admin"
	"github.com/daocloud/dap-base/internal/storage"
	"github.com/daocloud/dap-base/pkg/hash"

	"go.uber.org/zap"
)

type Handler interface {

	// List 管理员列表
	// @Tags API.admin
	// @Router /api/admin [get]
	List() core.HandlerFunc
}

type handler struct {
	logger  *zap.Logger
	hashids hash.Hash
	service admin.Service
}

func New(logger *zap.Logger, db storage.Repo) Handler {
	return &handler{
		logger:  logger,
		hashids: hash.New(configs.Get().HashIds.Secret, configs.Get().HashIds.Length),
		service: admin.New(db),
	}
}
