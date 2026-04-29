package k8sresource

import (
	"context"
	"dap-scheduler/internal/global"
	"dap-scheduler/pkg/k8sclient"
	"fmt"

	k8serr "k8s.io/apimachinery/pkg/api/errors"

	batchV1 "k8s.io/api/batch/v1"
	metaV1 "k8s.io/apimachinery/pkg/apis/meta/v1"
	v1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

func CreateK8sJob(namespace string, request *batchV1.Job) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	_, err = client.BatchV1().Jobs(namespace).Create(context.TODO(), request, metaV1.CreateOptions{})
	if err != nil {
		return err
	}
	return nil
}

func DeleteK8sJob(namespace string, jobName string) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	propagationPolicy := v1.DeletePropagationForeground
	err = client.BatchV1().Jobs(namespace).Delete(context.TODO(), jobName, metaV1.DeleteOptions{PropagationPolicy: &propagationPolicy})
	if err == nil {
		return nil
	}
	if k8serr.IsNotFound(err) {
		global.Logger.Warn(fmt.Sprintf("Job name %s not found in namespace %s", jobName, namespace))
		return nil
	}
	return err
}
