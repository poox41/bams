package task

import (
	"time"

	"gorm.io/gorm"
)

type Task struct {
	ID            uint
	TaskId        string         `gorm:"type:varchar(128);index:idx_task_id;comment:任务id"`
	TaskType      string         `gorm:"type:varchar(128);comment:任务类型：job deployment"`
	Namespace     string         `gorm:"type:varchar(128);comment:namespace"`
	EnableService bool           `gorm:"comment:是否创建service"`
	ServiceInfo   *string        `gorm:"type:text;;comment:service"`
	ServiceName   *string        `gorm:"type:varchar(128);comment:service名称"`
	EnableSecret  bool           `gorm:"comment:是否创建secret"`
	SecretInfo    *string        `gorm:"type:text;comment:secret定义"`
	SecretName    *string        `gorm:"type:varchar(128);comment:secret名称"`
	CallbackUrl   *string        `gorm:"type:varchar(512);comment:回调路由"`
	Deleted       gorm.DeletedAt `gorm:"softDelete:flag"`
	CreateTime    time.Time
	UpdateTime    *time.Time
}

func (t Task) TableName() string {
	return "task_task"
}

type TaskOrder struct {
	ID          uint
	TaskId      string     `gorm:"type:varchar(128);uniqueIndex:idx_id_type"`
	TaskType    string     `gorm:"type:varchar(128)"`
	OrderType   string     `gorm:"type:varchar(128);uniqueIndex:idx_id_type"`
	RequestData string     `gorm:"type:text"`
	OrderStatus string     `gorm:"type:varchar(128);index:idx_status"`
	LockId      *string    `gorm:"type:varchar(128)"`
	LockTime    *time.Time //被锁住的时间
	FreeTime    *time.Time //可以再次被从队列中拿出来的到期时间
	Deleted     *time.Time
	CreateTime  time.Time
	UpdateTime  *time.Time
}

func (taskorder *TaskOrder) TableName() string {
	return "task_order"
}

type JobTask struct {
	ID                 uint
	Namespace          string         `gorm:"type:varchar(128)"`
	TaskId             string         `gorm:"type:varchar(128);index:idx_task_id"`
	JobId              string         `gorm:"type:varchar(128)"`
	JsonData           string         `gorm:"type:text"`
	Status             string         `gorm:"type:varchar(128);index:idx_status"`
	StatusInfo         *string        `gorm:"type:varchar(128)"`
	Deleted            gorm.DeletedAt `gorm:"softDelete:flag"`
	CreateTime         time.Time
	UpdateTime         *time.Time
	StatusCreatingTime *time.Time //状态改为creating的时间
}

func (t JobTask) TableName() string {
	return "task_job"
}

type DeploymentTask struct {
	ID                 uint
	TaskId             string         `gorm:"index:idx_task_id"`
	Namespace          string         `gorm:"type:varchar(128)"`
	AppName            string         `gorm:"type:varchar(128)"`
	JsonData           string         `gorm:"type:text"`
	Status             string         `gorm:"index:idx_status"`
	StatusInfo         *string        `gorm:"type:varchar(128)"`
	Deleted            gorm.DeletedAt `gorm:"softDelete:flag"`
	CreateTime         time.Time
	UpdateTime         *time.Time
	StatusCreatingTime *time.Time //状态改为creating的时间
}

func (t DeploymentTask) TableName() string {
	return "task_deployment"
}

type K8sDispatch struct {
	ID          uint
	Host        string `gorm:"type:varchar(128)"`
	Port        uint16
	DisPatchId  uint
	AccessToken string `gorm:"type:text"`
	Delete      bool
	CreateTime  time.Time
	UpdateTime  *time.Time
}

func (dispatch *K8sDispatch) TableName() string {
	return "k8s_dispatch"
}
