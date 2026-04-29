package dispatch

import (
	"dap-scheduler/internal/global/errs"
	task2 "dap-scheduler/internal/model/task"
	"errors"
	"strconv"

	coreV1 "k8s.io/api/core/v1"
	"k8s.io/apimachinery/pkg/api/resource"
	metaV1 "k8s.io/apimachinery/pkg/apis/meta/v1"
	"k8s.io/apimachinery/pkg/util/intstr"
)

func coverResource(resources *task2.Resources) (map[coreV1.ResourceName]resource.Quantity, error) {
	resourceMap := make(map[coreV1.ResourceName]resource.Quantity)
	if resources == nil {
		return resourceMap, nil
	}
	if resources.Memory != nil {
		q, err := resource.ParseQuantity(strconv.FormatInt(*resources.Memory, 10) + "Mi")
		if err != nil {
			return nil, err
		}
		resourceMap[coreV1.ResourceMemory] = q
	}
	if resources.Cpu != nil {
		q, err := resource.ParseQuantity(strconv.FormatInt(*resources.Cpu, 10) + "m")
		if err != nil {
			return nil, err
		}
		resourceMap[coreV1.ResourceCPU] = q
	}
	if resources.Gpu != nil && *resources.Gpu != 0 {
		q, err := resource.ParseQuantity(strconv.FormatInt(*resources.Gpu, 10))
		if err != nil {
			return nil, err
		}
		// NVIDIA GPU配置
		//resourceMap["nvidia.com/gpu"] = q

		// 天数训练卡GPU配置（天数天垓100的每张卡的显存为32GB
		var copyQ resource.Quantity
		copyQ = q
		copyQ.Set(q.Value() * 100)
		resourceMap["iluvatar.ai/vcuda-core"] = copyQ // cuda核心，一张卡被分成100份（例如:节点上有两张卡，那么cuda核心总的可支配资源为200份）
		copyQ.Set(q.Value() * 128)
		resourceMap["iluvatar.ai/vcuda-memory"] = copyQ // 显存，一张卡被分成128份，每份256MB（例如：节点上有两张卡，那么显存总的可支配资源为256份）

	}
	return resourceMap, nil
}

func coverPorts(ports []int32) []coreV1.ContainerPort {
	containerPorts := make([]coreV1.ContainerPort, len(ports))
	for i, port := range ports {
		containerPorts[i] = coreV1.ContainerPort{
			ContainerPort: port,
		}
	}
	return containerPorts
}

func coverEnvs(envs []task2.EnvInfo) []coreV1.EnvVar {
	envVars := make([]coreV1.EnvVar, len(envs))
	for i, env := range envs {
		envVars[i] = coreV1.EnvVar{
			Name:  env.Name,
			Value: env.Value,
		}
	}
	return envVars
}

func coverVolumes(volumesInfo []task2.Volume) []coreV1.Volume {
	volumes := make([]coreV1.Volume, len(volumesInfo))
	for i, volumeInfo := range volumesInfo {
		if volumeInfo.HostPath != "" {
			volumes[i] = coreV1.Volume{
				Name: volumeInfo.Name,
				VolumeSource: coreV1.VolumeSource{
					HostPath: &coreV1.HostPathVolumeSource{
						Path: volumeInfo.HostPath,
					},
				},
			}
		} else if volumeInfo.Secret != nil {
			var items []coreV1.KeyToPath
			for _, i := range volumeInfo.Secret.Items {
				items = append(items, coreV1.KeyToPath(i))
			}
			volumes[i] = coreV1.Volume{
				Name: volumeInfo.Name,
				VolumeSource: coreV1.VolumeSource{
					Secret: &coreV1.SecretVolumeSource{
						SecretName:  volumeInfo.Secret.SecretName,
						Items:       items,
						DefaultMode: volumeInfo.Secret.DefaultMode,
					},
				},
			}
		}
	}
	return volumes
}

func coverVolumeMounts(mountsInfo []task2.VolumeMounts) []coreV1.VolumeMount {
	mounts := make([]coreV1.VolumeMount, len(mountsInfo))
	for i, mount := range mountsInfo {
		mounts[i] = coreV1.VolumeMount{
			Name:      mount.Name,
			MountPath: mount.MountPath,
		}
	}
	return mounts
}

func coverServicePort(ports []int32, targetPorts []int32) ([]coreV1.ServicePort, error) {
	if len(ports) != len(targetPorts) {
		return nil, errs.NewBizErr(400, "service's ports size error,port size and targetPort size must be the same")
	}
	servicePorts := make([]coreV1.ServicePort, len(ports))
	for i, port := range ports {
		servicePorts[i] = coreV1.ServicePort{
			Protocol:   "TCP",
			Port:       port,
			TargetPort: intstr.FromInt(int(targetPorts[i])),
			NodePort:   0,
		}
	}
	return servicePorts, nil
}

func genSecret(createInfo *task2.SecretCreateInfo) (*coreV1.Secret, error) {
	if createInfo.SecretName == "" {
		return nil, errors.New("secret name must input")
	}

	return &coreV1.Secret{
		ObjectMeta: metaV1.ObjectMeta{
			Name: createInfo.SecretName,
		},
		Immutable:  createInfo.Immutable,
		Data:       createInfo.Data,
		StringData: createInfo.StringData,
		Type:       coreV1.SecretType(createInfo.Type),
	}, nil
}
