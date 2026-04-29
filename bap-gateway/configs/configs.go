package configs

import (
	_ "embed"
	"fmt"
	"os"

	"github.com/daocloud/dap-gateway/pkg/env"
	"gopkg.in/yaml.v3"
)

var config = new(Config)

type Config struct {
	MySQL struct {
		ReadDSN  string `yaml:"readDSN"`
		WriteDSN string `yaml:"writeDSN"`
		Base     struct {
			MaxOpenConn     int `yaml:"maxopenconn"`
			MaxIdleConn     int `yaml:"maxidleconn"`
			ConnMaxLifeTime int `yaml:"connmaxlifetime"`
		} `yaml:"base"`
	} `yaml:"mysql"`

	Mail struct {
		Host string `yaml:"host"`
		Port int    `yaml:"port"`
		User string `yaml:"user"`
		Pass string `yaml:"pass"`
		To   string `yaml:"to"`
	} `yaml:"mail"`

	HashIds struct {
		Secret string `yaml:"secret"`
		Length int    `yaml:"length"`
	} `yaml:"hashids"`

	Language struct {
		Local string `yaml:"local"`
	} `yaml:"language"`

	EtcdURL string `yaml:"etcd_url"`

	NginxPath    string `yaml:"nginx_path"`
	ServerHost   string `yaml:"serve_host"`
	KubeDNS      string `yaml:"kubedns"`
	P8S          string `yaml:"p8s"`
	V1           string `yaml:"v1"`
	PredictProxy string `yaml:"predict_proxy"`
}

var (
	//go:embed dev_configs.yaml
	devConfigs []byte

	//go:embed uat_configs.yaml
	uatConfigs []byte

	//go:embed pro_configs.yaml
	proConfigs []byte
)

func init() {
	switch env.Active().Value() {
	case "dev":
		yaml.Unmarshal(devConfigs, config)
	case "uat":
		yaml.Unmarshal(uatConfigs, config)
	case "pro":
		yaml.Unmarshal(proConfigs, config)
	default:
		yaml.Unmarshal(devConfigs, config)
	}

	// 从环境变量获取配置
	if val, ok := os.LookupEnv("MYSQLDSN"); ok {
		fmt.Println("Get env MYSQLDSN")
		config.MySQL.WriteDSN = val
	}
	if val, ok := os.LookupEnv("ETCDURL"); ok {
		fmt.Println("Get env ETCDURL")
		config.EtcdURL = val
	}
	if val, ok := os.LookupEnv("SERVEHOST"); ok {
		fmt.Println("Get env SERVEHOST")
		config.ServerHost = val
	}
	if val, ok := os.LookupEnv("KUBEDNS"); ok {
		fmt.Println("Get env KUBEDNS")
		config.KubeDNS = val
	}
	if val, ok := os.LookupEnv("V1"); ok {
		fmt.Println("Get env V1")
		config.V1 = val
	}
	if val, ok := os.LookupEnv("PREDICT_PROXY"); ok {
		fmt.Println("Get env PREDICT_PROXY")
		config.PredictProxy = val
	}
}

func Get() Config {
	return *config
}
