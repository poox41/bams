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

	batchV1 "k8s.io/api/batch/v1"
	coreV1 "k8s.io/api/core/v1"
	metaV1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

var jobDispatchService = &JobDispatchService{}

func GetJobService() *JobDispatchService {
	return jobDispatchService
}

type JobDispatchService struct {
}

func (receiver *JobDispatchService) Create(jobTask *task3.CreateJobTask) error {
	meta := jobTask.MetaInfo
	jsonStr, err := json.Marshal(jobTask)
	if err != nil {
		return err
	}

	tx := storage.Db.Begin()
	defer func() {
		tx.Commit()
	}()
	jobClientRequest, err := receiver.genJobClientRequestInfo(&meta, jobTask.Containers, jobTask.Volumes, jobTask.JobId)
	if err != nil {
		return err
	}

	// 构建Secret
	var secretK8sRequest *coreV1.Secret
	var secretName *string
	if jobTask.EnableSecret {
		secretK8sRequest, err = genSecret(jobTask.SecretInfo)
		if err != nil {
			return err
		}
		secretName = &jobTask.SecretInfo.SecretName
	}

	// 构建Service
	var serviceK8sRequest *coreV1.Service
	var serviceName *string
	if jobTask.EnableService {
		labels := receiver.genJobLabels(meta.TaskId, jobTask.JobId)
		serviceK8sRequest, err = genJobService(jobTask.ServiceInfo, meta.TaskId, labels)
		if err != nil {
			return err
		}
		serviceName = &jobTask.ServiceInfo.ServiceName
	}
	// 存到数据库中
	if err := order.GetTaskOrderDaoWithDb().AddTask(meta.TaskId, task3.Job, task3.CREATE, string(jsonStr)); err != nil {
		tx.Rollback()
		return err
	}
	if err := task.GetTaskDaoWithDb().AddTask(meta, task3.Job, jobTask.EnableService, serviceK8sRequest, serviceName, jobTask.EnableSecret, secretK8sRequest, secretName); err != nil {
		tx.Rollback()
		return err
	}
	if err := task.GetJobTaskDaoWithDb().AddJob(meta.TaskId, jobTask.JobId, jobClientRequest, meta.Namespace); err != nil {
		tx.Rollback()
		return err
	}
	return nil
}

//根据参数生成K8S的Job Request
func (receiver *JobDispatchService) genJobClientRequestInfo(metaInfo *task3.MetaInfo, containersInfo []task3.ContainerCreateInfo, volumes []task3.Volume, jobId string) (*batchV1.Job, error) {
	labels := receiver.genJobLabels(metaInfo.TaskId, jobId)
	containers := make([]coreV1.Container, len(containersInfo))
	for i, info := range containersInfo {
		limitResource, err := coverResource(info.Resource.Limit)
		if err != nil {
			return nil, err
		}
		requestResource, err := coverResource(info.Resource.Request)
		if err != nil {
			return nil, err
		}
		containers[i] = coreV1.Container{
			Name:       metaInfo.TaskId + "-" + strconv.Itoa(i),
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
		}
	}
	job := batchV1.Job{
		ObjectMeta: metaV1.ObjectMeta{
			Name:   metaInfo.TaskId,
			Labels: labels,
		},
		Spec: batchV1.JobSpec{
			Template: coreV1.PodTemplateSpec{
				ObjectMeta: metaV1.ObjectMeta{
					Labels:      labels,
					Annotations: nil, // TODO  prometheus annotations
				},

				Spec: coreV1.PodSpec{
					Containers:    containers,
					Volumes:       coverVolumes(volumes),
					RestartPolicy: coreV1.RestartPolicyNever,
				},
			},
			BackoffLimit: util.CoverInt32Pointer(0),
		},
	}
	return &job, nil
}

func (receiver *JobDispatchService) genJobLabels(taskId string, jobId string) map[string]string {
	return map[string]string{"app": taskId, "dap_job_id": jobId}
}

func genJobService(createInfo *task3.ServiceCreateInfo, taskId string, labels map[string]string) (*coreV1.Service, error) {
	servicePorts, err := coverServicePort(createInfo.Port, createInfo.TargetPort)
	if err != nil {
		return nil, err
	}
	return &coreV1.Service{
		ObjectMeta: metaV1.ObjectMeta{
			Name:   taskId,
			Labels: labels,
		},
		Spec: coreV1.ServiceSpec{
			Ports:    servicePorts,
			Selector: map[string]string{"app": taskId},
		},
		Status: coreV1.ServiceStatus{},
	}, nil
}
