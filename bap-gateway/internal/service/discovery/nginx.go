package discovery

import (
	"bytes"
	_ "embed"
	"fmt"
	"os"
	"os/exec"
	"strings"
	"sync"

	"github.com/daocloud/dap-gateway/configs"
	"github.com/daocloud/dap-gateway/pkg/errors"
	"go.uber.org/zap"
)

// 其他服务注册
const DefaultConfig = `
		location ^~ /%s/ {
			proxy_redirect off;
			proxy_set_header Upgrade $http_upgrade;
			proxy_set_header Connection "upgrade";
			proxy_set_header X-Real-IP $remote_addr;
			proxy_pass %s;
			proxy_http_version 1.1;
			proxy_connect_timeout 86400;
			proxy_read_timeout 86400;
			client_max_body_size 500m;
		}
		#__replace__`

// 注册v1服务
const V1Config = `
		location /v1/ {
			client_max_body_size 0;
			proxy_connect_timeout 86400;
			proxy_redirect off;
			proxy_read_timeout 86400;
			proxy_set_header Host $host:$proxy_port;
			proxy_set_header X-Real-IP $remote_addr;
			proxy_set_header REMOTE-HOST $remote_addr;
			proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
			proxy_pass   http://%s.dap-system.svc.cluster.local:8081;
		}
		#__replace__`

// 注册predict-proxy服务
const PredicProxyConfig = `
		location /predict_proxy/ {
			add_header 'Access-Control-Allow-Origin' "*" always;
			add_header 'Access-Control-Allow-Headers' '*' always;
            add_header 'Access-Control-Max-Age' 86400 always;
			add_header 'Access-Control-Allow-Methods' 'GET, POST, PUT, PATCH, DELETE, OPTIONS' always;
			add_header 'Access-Control-Allow-Credentials' "true" always;
			client_max_body_size 0;
			proxy_connect_timeout 86400;
			proxy_redirect off;
			proxy_read_timeout 86400;
			proxy_set_header Upgrade $http_upgrade;
			proxy_set_header Connection "upgrade";
			proxy_http_version 1.1;
			proxy_set_header Host $host:$proxy_port;
			proxy_set_header X-Real-IP $remote_addr;
			proxy_set_header REMOTE-HOST $remote_addr;
			proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
			proxy_pass   http://%s.dap-system.svc.cluster.local:8080;
		}
		#__replace__`

// 注册prometheus服务
const P8SConfig = `
		location /prometheus/ {
			add_header 'Access-Control-Allow-Origin' "*" always;
			add_header 'Access-Control-Allow-Headers' '*' always;
            add_header 'Access-Control-Max-Age' 86400 always;
			add_header 'Access-Control-Allow-Credentials' "true" always;
			proxy_set_header Host $host:$proxy_port;
			rewrite  ^\/prometheus/(.*)$ /$1 break;
			proxy_pass   http://%s.dap-system.svc.cluster.local:9090;
		}
		#__replace__`

//go:embed nginx.conf
var devConfigs []byte

type NginxDog struct {
	lock sync.Mutex
	log  *zap.Logger
}

// 获取nginx配置
func (n *NginxDog) GetOriginConfig() (string, error) {
	b, err := os.ReadFile(configs.Get().NginxPath)
	if err != nil {
		return "", err
	}
	return string(b), nil
}

// 重载nginx配置
func (n *NginxDog) ReloadConfig(svcList map[string]string) error {
	n.lock.Lock()
	defer n.lock.Unlock()
	newConfig := string(devConfigs)

	// 注册p8s
	newConfig = strings.Replace(newConfig, "#__replace__", fmt.Sprintf(P8SConfig, configs.Get().P8S), 1)

	// 注册v1 dap-server
	newConfig = strings.Replace(newConfig, "#__replace__", fmt.Sprintf(V1Config, configs.Get().V1), 1)

	// 注册predict-proxy服务
	newConfig = strings.Replace(newConfig, "#__replace__", fmt.Sprintf(PredicProxyConfig, configs.Get().PredictProxy), 1)

	for k, v := range svcList {
		serverName := strings.Replace(k, ETCDPROXYKEY, "", 1)
		var cf string
		switch serverName {
		case "v1":
			cf = fmt.Sprintf(V1Config, v)
		case "prometheus":
			cf = fmt.Sprintf(P8SConfig, v)
		default:
			cf = fmt.Sprintf(DefaultConfig, serverName, v)
		}
		newConfig = strings.Replace(newConfig, "#__replace__", cf, 1)
	}

	// 替换DNS服务地址
	newConfig = strings.Replace(newConfig, "__kubedns__", configs.Get().KubeDNS, -1)

	// 写文件
	os.WriteFile(configs.Get().NginxPath, []byte(newConfig), 0666)

	// reload nginx
	n.log.Info(fmt.Sprintf("start nginx reload %v", svcList))
	cmd := exec.Command("nginx", "-s", "reload")
	var out bytes.Buffer
	cmd.Stderr = &out
	if err := cmd.Run(); err != nil {
		return errors.New(fmt.Sprintf("err %s , output %s", err.Error(), out.String()))
	}
	return nil
}

// 修改事件
func (n *NginxDog) PutFunc(svcList map[string]string, k, v string) error {
	return n.ReloadConfig(svcList)
}

// 删除事件
func (n *NginxDog) DelFunc(svcList map[string]string, k string) error {
	return n.ReloadConfig(svcList)
}
