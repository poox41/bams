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

func CreateK8sSecret(namespace string, k8sRequestJson string) error {
	var request v1.Secret
	if err := json.Unmarshal([]byte(k8sRequestJson), &request); err != nil {
		return err
	}
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	if _, err := client.CoreV1().Secrets(namespace).Create(context.TODO(), &request, metaV1.CreateOptions{}); err != nil {
		return err
	}
	return nil
}

func DeleteK8sSecret(namespace string, secretName string) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	err = client.CoreV1().Secrets(namespace).Delete(context.TODO(), secretName, metaV1.DeleteOptions{})
	if err == nil {
		return nil
	}
	if k8serr.IsNotFound(err) {
		global.Logger.Warn(fmt.Sprintf("Secret name %s not found in namespace %s", secretName, namespace))
		return nil
	}
	return err
}
