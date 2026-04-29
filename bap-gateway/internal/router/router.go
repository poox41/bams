package router

import (
	"github.com/daocloud/dap-gateway/internal/metrics"
	"github.com/daocloud/dap-gateway/internal/pkg/core"
	"github.com/daocloud/dap-gateway/internal/pkg/svcdiscovery"
	"github.com/daocloud/dap-gateway/internal/storage"
	"github.com/daocloud/dap-gateway/pkg/errors"

	"go.uber.org/zap"
)

type resource struct {
	mux    core.Mux
	logger *zap.Logger
	db     storage.Repo
	ser    *svcdiscovery.ServiceDiscovery
}

type Server struct {
	Mux core.Mux
	Db  storage.Repo
}

func NewHTTPServer(logger *zap.Logger, ser *svcdiscovery.ServiceDiscovery) (*Server, error) {
	if logger == nil {
		return nil, errors.New("logger required")
	}

	r := new(resource)
	r.logger = logger
	r.ser = ser

	// 初始化 DB
	dbRepo, err := storage.New()
	if err != nil {
		logger.Fatal("new db err", zap.Error(err))
	}
	r.db = dbRepo

	mux, err := core.New(logger,
		core.WithEnableCors(),
		core.WithEnableRate(),
		core.WithRecordMetrics(metrics.RecordHandler(logger)),
	)

	if err != nil {
		panic(err)
	}

	r.mux = mux

	// 设置 API 路由
	setApiRouter(r)

	s := new(Server)
	s.Mux = mux
	s.Db = r.db

	return s, nil
}
