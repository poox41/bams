package configs

import (
	_ "embed"
	"fmt"
	"os"

	"github.com/daocloud/dap-base/pkg/env"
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
}

func Get() Config {
	return *config
}
