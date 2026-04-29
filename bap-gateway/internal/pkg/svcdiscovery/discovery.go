package svcdiscovery

import (
	"context"
	"fmt"
	"strings"
	"sync"

	"github.com/coreos/etcd/mvcc/mvccpb"
	"go.etcd.io/etcd/clientv3"
	"go.uber.org/zap"
)

const ETCDPROXYKEY = "/dap/proxy/router/"

type Watcher interface {
	// 新增事件
	PutFunc(svcList map[string]string, k string, v string) error

	// 删除事件
	DelFunc(svcList map[string]string, k string) error
}

type ServiceDiscovery struct {
	cli        *clientv3.Client  //etcd client
	serverList map[string]string //服务列表
	lock       sync.Mutex
	log        *zap.Logger
}

//NewServiceDiscovery  新建发现服务
func NewServiceDiscovery(logger *zap.Logger, endpoints []string) *ServiceDiscovery {
	// TODO 暂时不做ETCD注册监听
	// cli, err := clientv3.New(clientv3.Config{
	// 	Endpoints:   endpoints,
	// 	DialTimeout: 5 * time.Second,
	// })
	// if err != nil {
	// 	logger.Fatal(err.Error())
	// }

	return &ServiceDiscovery{
		cli:        nil,
		serverList: make(map[string]string),
		log:        logger,
	}
}

//WatchService 初始化服务列表和监视
func (s *ServiceDiscovery) WatchService(prefix string, dog Watcher) error {
	//根据前缀获取现有的key
	resp, err := s.cli.Get(context.Background(), prefix, clientv3.WithPrefix())
	if err != nil {
		return err
	}

	for _, ev := range resp.Kvs {
		s.SetServiceList(string(ev.Key), string(ev.Value))
	}

	//监视前缀，修改变更的server
	go s.watcher(prefix, dog)
	return nil
}

//watcher 监听前缀
func (s *ServiceDiscovery) watcher(prefix string, dog Watcher) {
	rch := s.cli.Watch(context.Background(), prefix, clientv3.WithPrefix())
	s.log.Info(fmt.Sprintf("watching prefix  %s", prefix))
	for wresp := range rch {
		for _, ev := range wresp.Events {
			switch ev.Type {
			case mvccpb.PUT: //修改或者新增
				s.SetServiceList(string(ev.Kv.Key), string(ev.Kv.Value))
				if err := dog.PutFunc(s.serverList, string(ev.Kv.Key), string(ev.Kv.Value)); err != nil {
					s.log.Error(fmt.Sprintf("put func error %s", err.Error()))
				}
			case mvccpb.DELETE: //删除
				s.DelServiceList(string(ev.Kv.Key))
				if err := dog.DelFunc(s.serverList, string(ev.Kv.Key)); err != nil {
					s.log.Error(fmt.Sprintf("del func error %s", err.Error()))
				}
			}
		}
	}
}

func (s *ServiceDiscovery) List(k string) (map[string]string, error) {
	kvMap := map[string]string{}
	getResp, err := s.cli.Get(context.TODO(), k, clientv3.WithPrefix())
	if err != nil {
		return nil, err
	}
	for _, kvPair := range getResp.Kvs {
		kvMap[string(kvPair.Key)] = string(kvPair.Value)
	}
	return kvMap, err
}

func (s *ServiceDiscovery) SetServiceList(key, val string) {
	s.lock.Lock()
	defer s.lock.Unlock()
	s.serverList[strings.Replace(key, ETCDPROXYKEY, "", 1)] = string(val)
	s.log.Info(fmt.Sprintf("put key: %s, val: %s", key, val))
}

//GetServices 获取服务地址
func (s *ServiceDiscovery) GetServices() map[string]string {
	s.lock.Lock()
	defer s.lock.Unlock()
	addrs := make(map[string]string)

	for k, v := range s.serverList {
		addrs[k] = v
	}
	return addrs
}

// 删除
func (s *ServiceDiscovery) DelServiceList(key string) {
	s.lock.Lock()
	defer s.lock.Unlock()
	delete(s.serverList, strings.Replace(key, ETCDPROXYKEY, "", 1))
	s.log.Info(fmt.Sprintf("del key: %s", key))
}

//Close 关闭服务
func (s *ServiceDiscovery) Close() error {
	return s.cli.Close()
}
