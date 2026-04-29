package discovery

import (
	"fmt"

	"github.com/daocloud/dap-gateway/internal/pkg/svcdiscovery"
	"github.com/daocloud/dap-gateway/internal/storage"
	"go.uber.org/zap"
)

type Service interface {
	ListService() (map[string]string, error)
	CreateService(serviceName, serviceHost string) error
}

const ETCDPROXYKEY = "/dap/router/proxy"

type service struct {
	db  storage.Repo
	ser *svcdiscovery.ServiceDiscovery
	d   *NginxDog
}

func New(db storage.Repo, logger *zap.Logger, ser *svcdiscovery.ServiceDiscovery) Service {
	d := &NginxDog{
		log: logger,
	}
	// 先watch，再做初始化reload
	// ser.WatchService(svcdiscovery.ETCDPROXYKEY, d)

	if err := d.ReloadConfig(nil); err != nil {
		logger.Error(fmt.Sprintf("init nginx error %s", err.Error()))
	}
	return &service{db: db, ser: ser, d: d}
}
