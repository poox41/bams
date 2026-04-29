package model

//import "github.com/daocloud/dap-gateway/internal/repository/mysql/base"

type Admin struct {
	*Base
	Username string `json:"username" gorm:"size:128;not null;default:'';comment:用户名"`
	Password string `json:"password" gorm:"size:128;not null;default:'';comment:密码"`
}
