package task

const (
	NvidiaGpu   = "nvidia.com/gpu"
	IluvatarGpu = "iluvatar.ai/vcuda-memory"
)

type OrderStatus string
type JobStatus string
type DeploymentStatus string

const (
	// CREATE 指定类型 order type
	CREATE                   = string("CREATE")
	RESTART                  = string("RESTART")
	STOP                     = string("STOP")
	DELETE                   = string("DELETE")
	Job                      = "JOB"
	Deployment               = "DEPLOYMENT"
	OrderSuccess OrderStatus = "success"
	OrderFailed  OrderStatus = "failed"
)

const (
	JobWaiting  = JobStatus("WAITING")
	JobCreating = JobStatus("CREATING")
	JobRunning  = JobStatus("RUNNING")
	JobFailed   = JobStatus("FAILED")
	JobSuccess  = JobStatus("SUCCESS")
	JobStop     = JobStatus("STOP")
	JobCancel   = JobStatus("CANCEL")
	JobDeleted  = JobStatus("DELETED")
)

const (
	DeploymentWaiting  = DeploymentStatus("WAITING")
	DeploymentCreating = DeploymentStatus("CREATING")
	DeploymentRunning  = DeploymentStatus("RUNNING")
	DeploymentPending  = DeploymentStatus("PENDING")
	DeploymentFailed   = DeploymentStatus("FAILED")
	DeploymentStop     = DeploymentStatus("STOP")
	DeploymentCancel   = DeploymentStatus("CANCEL")
	DeploymentDeleted  = DeploymentStatus("DELETED")
)

type JobStatusInfo struct {
	TaskId        string
	OrderStatus   string         // READY,PROCESSING,FINISHED
	TaskStatus    string         // WAITING 排队中 ,CREATING 创建中 ,RUNNING 运行中 ,FAILED 失败 ,SUCCESS 成功 , STOP 停止 ,CANCEL 取消 ,DELETED 资源删除
	StatusInfo    string         // 状态详情
	ServiceStatus *ServiceStatus // 创建的Service的信息
}

type ServiceStatus struct {
	ClusterIP *string
	Ports     []ServicePortStatus
}

type ServicePortStatus struct {
	NodePort   int32
	Port       int32
	TargetPort int32
}

type DeploymentStatusInfo struct {
	TaskId        string
	OrderStatus   string         // READY,PROCESSING,FINISHED
	TaskStatus    string         // WAITING 排队中 ,CREATING 创建中 ,RUNNING 运行中 ,FAILED 失败 ,STOP 停止 ,CANCEL 取消 ,DELETED 资源删除
	StatusInfo    string         // 状态详情
	ServiceStatus *ServiceStatus // 创建的Service的信息
}

type CallBackModel struct {
	TaskId    string `json:"taskId"`
	OldStatus string `json:"oldStatus"`
	NewStatus string `json:"newStatus"`
}

// OrderResult 指令执行状态结构题
type OrderResult struct {
	Err error

	// success、failed、""
	Status OrderStatus

	// task对应id
	TaskId string
}

type MetaInfo struct {
	TaskId      string  `json:"task_id" binding:"required"`   // Task的ID
	Namespace   string  `json:"namespace" binding:"required"` // 租户的命名空间
	CallbackUrl *string `json:"callback_url"`                 // 状态变更的回调URL，可以留空
}

// CreateJobTask 创建K8S Job类型任务的request
type CreateJobTask struct {
	MetaInfo      MetaInfo              `json:"meta_info" binding:"required"`
	EnableService bool                  `json:"enable_service"` // 是否开启Service
	ServiceInfo   *ServiceCreateInfo    `json:"service_info"`
	EnableSecret  bool                  `json:"enable_secret"`
	SecretInfo    *SecretCreateInfo     `json:"secret_info"`
	JobId         string                `json:"job_id" binding:"required"`
	Containers    []ContainerCreateInfo `json:"containers"`
	Volumes       []Volume              `json:"volumes"`
}

// CreateDeploymentTask 创建K8S Deployment类型任务的request
type CreateDeploymentTask struct {
	MetaInfo      MetaInfo              `json:"meta_info" binding:"required"`
	EnableService bool                  `json:"enable_service"`
	ServiceInfo   *ServiceCreateInfo    `json:"service_info"`
	EnableSecret  bool                  `json:"enable_secret"`
	SecretInfo    *SecretCreateInfo     `json:"secret_info"`
	Replicas      *int32                `json:"replicas" binding:"required"` // 副本数
	Name          string                `json:"name" binding:"required"`     // Deployment名称
	InitContainer *ContainerCreateInfo  `json:"init_container"`
	Containers    []ContainerCreateInfo `json:"containers" binding:"required"`
	Volumes       []Volume              `json:"volumes"`
}

type ContainerCreateInfo struct {
	Image    string         `json:"image" binding:"required"`
	WorkDir  *string        `json:"work_dir"`
	Resource ResourceInfo   `json:"resource"`
	Commands []string       `json:"commands"`
	Args     []string       `json:"args"`
	Envs     []EnvInfo      `json:"envs"`
	Ports    []int32        `json:"ports"`
	Mounts   []VolumeMounts `json:"mounts" binding:"required"`
}

type ResourceInfo struct {
	Request *Resources `json:"request"`
	Limit   *Resources `json:"limit"`
}

type Resources struct {
	Cpu    *int64 `json:"cpu"`    //CPU，每个逻辑核心被分为1000份，例 1500=1.5核
	Memory *int64 `json:"memory"` //内存，单位 MiB
	Gpu    *int64 `json:"gpu"`
}

type EnvInfo struct {
	Name  string `json:"name" binding:"required"`
	Value string `json:"value" binding:"required"`
}

type VolumeMounts struct {
	Name      string `json:"name" binding:"required"`
	MountPath string `json:"mount_path" binding:"required"`
}

type Volume struct {
	Name     string            `json:"name" binding:"required"`
	HostPath string            `json:"host_path"`
	Secret   *SecretVolumeInfo `json:"secret"`
}

type ServiceCreateInfo struct {
	ServiceName string  `json:"service_name" binding:"required"`
	Port        []int32 `json:"port"`        // 数组的每个值和targetPort的都应该一一对应
	TargetPort  []int32 `json:"target_port"` // 数组的每个值和Port的都应该一一对应
}

type SecretCreateInfo struct {
	SecretName string            `json:"name" binding:"required"`
	Immutable  *bool             `json:"immutable,omitempty"`
	Data       map[string][]byte `json:"data,omitempty"`
	StringData map[string]string `json:"string_data,omitempty"`
	Type       string            `json:"type,omitempty"`
}

type SecretVolumeInfo struct {
	SecretName  string      `json:"name" binding:"required"`
	Items       []KeyToPath `json:"items,omitempty"`
	Type        string      `json:"type,omitempty"`
	DefaultMode *int32      `json:"defaultMode,omitempty"`
}

type KeyToPath struct {
	Key  string `json:"key" protobuf:"bytes,1,opt,name=key"`
	Path string `json:"path" protobuf:"bytes,2,opt,name=path"`
	Mode *int32 `json:"mode,omitempty" protobuf:"varint,3,opt,name=mode"`
}
