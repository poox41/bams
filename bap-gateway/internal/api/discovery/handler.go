package discovery

import (
	"github.com/daocloud/dap-gateway/configs"
	"github.com/daocloud/dap-gateway/internal/pkg/core"
	"github.com/daocloud/dap-gateway/internal/pkg/svcdiscovery"
	"github.com/daocloud/dap-gateway/internal/service/discovery"
	"github.com/daocloud/dap-gateway/internal/storage"
	"github.com/daocloud/dap-gateway/pkg/hash"

	"go.uber.org/zap"
)

type Handler interface {

	// List 管理员列表
	// @Tags API.admin
	// @Router /api/admin [get]
	List() core.HandlerFunc
	CreateService() core.HandlerFunc
}

type handler struct {
	logger  *zap.Logger
	hashids hash.Hash
	service discovery.Service
}

func New(logger *zap.Logger, db storage.Repo, ser *svcdiscovery.ServiceDiscovery) Handler {
	return &handler{
		logger:  logger,
		hashids: hash.New(configs.Get().HashIds.Secret, configs.Get().HashIds.Length),
		service: discovery.New(db, logger, ser),
	}
}
