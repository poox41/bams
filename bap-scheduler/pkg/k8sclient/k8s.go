package k8sclient

import (
	"dap-scheduler/config"
	"dap-scheduler/internal/dao/dispatch"
	"errors"
	"math"
	"net"
	"strconv"

	"k8s.io/client-go/kubernetes"
	"k8s.io/client-go/rest"
)

var (
	Client *ClientManager
)

type ClientManager struct {
	clientMap       map[uint]*kubernetes.Clientset
	inClusterClient *kubernetes.Clientset
}

func init() {
	Client = NewClientManager()
}

func NewClientManager() *ClientManager {
	return &ClientManager{
		clientMap: make(map[uint]*kubernetes.Clientset),
	}
}

// GetClientFromDb 从Manager中获取K8S client，会缓存每个client
func (manager *ClientManager) GetClientFromDb(dispatchId uint) (*kubernetes.Clientset, error) {
	clientCache := manager.clientMap[dispatchId]
	if clientCache != nil {
		return clientCache, nil
	}
	clientSet, err := newClientSet(dispatchId)
	if err != nil {
		return nil, err
	}
	manager.clientMap[dispatchId] = clientSet
	return clientSet, nil
}

func (manager *ClientManager) GetClient() (*kubernetes.Clientset, error) {
	client, _ := manager.GetDefaultClient()
	if client != nil {
		return client, nil
	}
	client, err := manager.GetClientFromInCluster()
	if err != nil {
		return nil, err
	}
	return client, nil
}

// GetDefaultClient 尝试从配置文件中构建Client
func (manager *ClientManager) GetDefaultClient() (*kubernetes.Clientset, error) {
	clientCache := manager.clientMap[math.MaxUint]
	if clientCache != nil {
		return clientCache, nil
	}
	defaultClient := config.Get().DefaultClient
	if !defaultClient.Enable {
		return nil, nil
	}
	clientSet, err := CreateNewClientSet(&defaultClient.Host, defaultClient.Port, &defaultClient.AccessToken)
	if err != nil {
		return nil, err
	}
	manager.clientMap[math.MaxUint] = clientSet
	return clientSet, nil
}

// GetClientFromInCluster 从Manager中获取K8S client，会缓存每个client
func (manager *ClientManager) GetClientFromInCluster() (*kubernetes.Clientset, error) {
	if manager.inClusterClient != nil {
		return manager.inClusterClient, nil
	}
	config, err := rest.InClusterConfig()
	if err != nil {
		return nil, err
	}
	// create the clientSet
	clientSet, err := kubernetes.NewForConfig(config)
	if err != nil {
		return nil, err
	}
	manager.inClusterClient = clientSet
	return clientSet, nil
}

// 新建一个k8s client，会从db中获取构建信息
func newClientSet(dispatchId uint) (*kubernetes.Clientset, error) {
	dispatchDb := dispatch.FindByDisPatchId(dispatchId)
	if dispatchDb == nil {
		return nil, errors.New("dispatchId not found")
	}
	return CreateNewClientSet(&dispatchDb.Host, dispatchDb.Port, &dispatchDb.AccessToken)
}

// CreateNewClientSet 根据host和token新建一个K8S client
func CreateNewClientSet(host *string, port uint16, accessToken *string) (*kubernetes.Clientset, error) {
	tlsClientConfig := rest.TLSClientConfig{
		Insecure: true,
	}
	config := rest.Config{
		Host:            "https://" + net.JoinHostPort(*host, strconv.Itoa(int(port))),
		BearerToken:     *accessToken,
		TLSClientConfig: tlsClientConfig,
	}
	return kubernetes.NewForConfig(&config)
}
