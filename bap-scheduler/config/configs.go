package config

import (
	_ "embed"
	"fmt"
	"os"

	"dap-scheduler/pkg/env"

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

	Language struct {
		Local string `yaml:"local"`
	} `yaml:"language"`

	Server struct {
		Mode string `yaml:"mode"`
	} `yaml:"server"`

	DefaultClient struct {
		Enable      bool   `yaml:"enable"`
		Host        string `yaml:"host"`
		Port        uint16 `yaml:"port"`
		AccessToken string `yaml:"accesstoken"`
	} `yaml:"defaultclient"`
}

var (
	//go:embed dev_configs.yaml
	devConfigs []byte

	//go:embed pro_configs.yaml
	proConfigs []byte
)

func init() {
	switch env.Active().Value() {
	case "dev":
		yaml.Unmarshal(devConfigs, config)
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
}

func Get() Config {
	return *config
}
