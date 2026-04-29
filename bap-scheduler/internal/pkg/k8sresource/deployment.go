package k8sresource

import (
	"context"
	"dap-scheduler/internal/global"
	"dap-scheduler/pkg/k8sclient"
	"fmt"

	k8serr "k8s.io/apimachinery/pkg/api/errors"

	appsv1 "k8s.io/api/apps/v1"
	metaV1 "k8s.io/apimachinery/pkg/apis/meta/v1"
	v1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

func CreateK8sDeployment(namespace string, request *appsv1.Deployment) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	_, err = client.AppsV1().Deployments(namespace).Create(context.TODO(), request, metaV1.CreateOptions{})
	if err != nil {
		return err
	}
	return nil
}

func DeleteK8sDeployment(namespace string, deployName string) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	propagationPolicy := v1.DeletePropagationForeground
	err = client.AppsV1().Deployments(namespace).Delete(context.TODO(), deployName, metaV1.DeleteOptions{PropagationPolicy: &propagationPolicy})
	if err == nil {
		return nil
	}
	if k8serr.IsNotFound(err) {
		global.Logger.Warn(fmt.Sprintf("Deployment name %s not found in namespace %s", deployName, namespace))
		return nil
	}
	return err
}

func RestartDeployment(namespace string, deployName string, replicas *int32) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	// 将deployment的Replicas恢复
	deploymentK8s, err := client.AppsV1().Deployments(namespace).Get(context.TODO(), deployName, v1.GetOptions{})
	if err != nil {
		return err
	}
	deploymentK8s.Spec.Replicas = replicas
	if _, err := client.AppsV1().Deployments(namespace).Update(context.TODO(), deploymentK8s, v1.UpdateOptions{}); err != nil {
		return err
	}
	return nil
}
