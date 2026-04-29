package dispatch

import (
	"dap-scheduler/internal/dao/order"
	"dap-scheduler/internal/dao/task"
	task3 "dap-scheduler/internal/model/task"
	"dap-scheduler/internal/pkg/util"
	"dap-scheduler/internal/pkg/util/string_util"
	"dap-scheduler/internal/storage"
	"encoding/json"
	"strconv"

	v1 "k8s.io/api/apps/v1"
	coreV1 "k8s.io/api/core/v1"
	metaV1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

var deploymentDispatchService = &DeploymentService{}

func GetDeploymentService() *DeploymentService {
	return deploymentDispatchService
}

type DeploymentService struct {
}

func (receiver *DeploymentService) Create(deploymentTask *task3.CreateDeploymentTask) error {
	// TODO check param
	meta := deploymentTask.MetaInfo
	jsonStr, err := json.Marshal(deploymentTask)
	if err != nil {
		return err
	}
	tx := storage.Db.Begin()
	defer func() {
		tx.Commit()
	}()
	deploymentRequest, err := receiver.genDeploymentClientRequestInfo(deploymentTask)
	if err != nil {
		return err
	}
	// 构建Secret
	var secretK8sRequest *coreV1.Secret
	var secretName *string
	if deploymentTask.EnableSecret {
		secretK8sRequest, err = genSecret(deploymentTask.SecretInfo)
		if err != nil {
			return err
		}
		secretName = &deploymentTask.SecretInfo.SecretName
	}

	// 构建Service
	var serviceK8sRequest *coreV1.Service
	var serviceName *string
	if deploymentTask.EnableService {
		labels := receiver.genDeploymentLabels(deploymentTask.Name)
		serviceK8sRequest, err = genDeploymentService(deploymentTask.ServiceInfo, labels)
		if err != nil {
			return err
		}
		serviceName = &deploymentTask.ServiceInfo.ServiceName
	}

	if err := order.GetTaskOrderDaoWithDb().AddTask(meta.TaskId, task3.Deployment, task3.CREATE, string(jsonStr)); err != nil {
		tx.Rollback()
		return err
	}
	if err := task.GetTaskDaoWithDb().AddTask(meta, task3.Deployment, deploymentTask.EnableService, serviceK8sRequest, serviceName, deploymentTask.EnableSecret, secretK8sRequest, secretName); err != nil {
		tx.Rollback()
		return err
	}
	if err := task.GetDeploymentTaskDaoWithDb(tx).AddDeployment(meta.TaskId, deploymentRequest.Name, deploymentRequest, meta.Namespace); err != nil {
		tx.Rollback()
		return err
	}
	return nil
}

func (receiver *DeploymentService) genDeploymentLabels(appName string) map[string]string {
	return map[string]string{"app": appName}
}

func (receiver *DeploymentService) genDeploymentClientRequestInfo(deploymentTask *task3.CreateDeploymentTask) (*v1.Deployment, error) {
	meta := deploymentTask.MetaInfo
	labels := receiver.genDeploymentLabels(deploymentTask.Name)

	containers := make([]coreV1.Container, len(deploymentTask.Containers))
	for i, info := range deploymentTask.Containers {
		limitResource, err := coverResource(info.Resource.Limit)
		if err != nil {
			return nil, err
		}
		requestResource, err := coverResource(info.Resource.Request)
		if err != nil {
			return nil, err
		}
		containers[i] = coreV1.Container{
			Name:       deploymentTask.Name + "-" + strconv.Itoa(i),
			Image:      info.Image,
			Command:    info.Commands,
			Args:       info.Args,
			WorkingDir: string_util.CoverNilString(info.WorkDir),
			Resources: coreV1.ResourceRequirements{
				Limits:   limitResource,
				Requests: requestResource,
			},
			Ports:        coverPorts(info.Ports),
			Env:          coverEnvs(info.Envs),
			VolumeMounts: coverVolumeMounts(info.Mounts),
			SecurityContext: &coreV1.SecurityContext{
				Privileged: util.ToPointer(false),
			},
			ImagePullPolicy: coreV1.PullIfNotPresent,
		}
	}

	initContainer := deploymentTask.InitContainer
	var initContainerRequest []coreV1.Container
	if initContainer != nil {
		limitResource, err := coverResource(initContainer.Resource.Limit)
		if err != nil {
			return nil, err
		}
		requestResource, err := coverResource(initContainer.Resource.Request)
		if err != nil {
			return nil, err
		}
		initContainerRequest = []coreV1.Container{{
			Name:       deploymentTask.Name + "_init",
			Image:      initContainer.Image,
			Command:    initContainer.Commands,
			Args:       initContainer.Args,
			WorkingDir: string_util.CoverNilString(initContainer.WorkDir),
			Ports:      coverPorts(initContainer.Ports),
			Env:        coverEnvs(initContainer.Envs),
			Resources: coreV1.ResourceRequirements{
				Limits:   limitResource,
				Requests: requestResource,
			},
			VolumeMounts: coverVolumeMounts(initContainer.Mounts),
		}}
	}
	deployment := v1.Deployment{
		ObjectMeta: metaV1.ObjectMeta{
			Name:      deploymentTask.Name,
			Namespace: meta.Namespace,
			Labels:    labels,
		},
		Spec: v1.DeploymentSpec{
			Replicas: deploymentTask.Replicas,
			Selector: &metaV1.LabelSelector{
				MatchLabels: labels,
			},
			Template: coreV1.PodTemplateSpec{
				ObjectMeta: metaV1.ObjectMeta{
					Labels: labels,
				},
				Spec: coreV1.PodSpec{
					Volumes:        coverVolumes(deploymentTask.Volumes),
					InitContainers: initContainerRequest,
					Containers:     containers,
				},
			},
		},
	}
	return &deployment, nil
}

func genDeploymentService(createInfo *task3.ServiceCreateInfo, labels map[string]string) (*coreV1.Service, error) {
	servicePorts, err := coverServicePort(createInfo.Port, createInfo.TargetPort)
	if err != nil {
		return nil, err
	}
	return &coreV1.Service{
		ObjectMeta: metaV1.ObjectMeta{
			Name:   createInfo.ServiceName,
			Labels: labels,
		},
		Spec: coreV1.ServiceSpec{
			Ports:    servicePorts,
			Selector: labels,
		},
		Status: coreV1.ServiceStatus{},
	}, nil
}
