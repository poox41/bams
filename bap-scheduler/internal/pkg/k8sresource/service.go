package k8sresource

import (
	"context"
	"dap-scheduler/internal/global"
	"dap-scheduler/pkg/k8sclient"
	"encoding/json"
	"fmt"

	k8serr "k8s.io/apimachinery/pkg/api/errors"

	v1 "k8s.io/api/core/v1"
	metaV1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

func CreateK8sService(namespace string, k8sRequestJson string) error {
	var request v1.Service
	if err := json.Unmarshal([]byte(k8sRequestJson), &request); err != nil {
		return err
	}
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	if _, err := client.CoreV1().Services(namespace).Create(context.TODO(), &request, metaV1.CreateOptions{}); err != nil {
		return err
	}
	return nil
}

func DeleteK8sService(namespace string, serviceName string) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	err = client.CoreV1().Services(namespace).Delete(context.TODO(), serviceName, metaV1.DeleteOptions{})
	if err == nil {
		return nil
	}
	if k8serr.IsNotFound(err) {
		global.Logger.Warn(fmt.Sprintf("Service name %s not found in namespace %s", serviceName, namespace))
		return nil
	}
	return err
}
