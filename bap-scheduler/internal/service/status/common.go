package status

import (
	"context"
	"dap-scheduler/internal/pkg/util"
	"dap-scheduler/pkg/k8sclient"
	"errors"
	v1 "k8s.io/api/core/v1"
	v12 "k8s.io/apimachinery/pkg/apis/meta/v1"
	"strings"
)

type StatusCollect struct {
	phases []v1.PodPhase
}

func (coll StatusCollect) isAllSucceeded() bool {
	for _, phase := range coll.phases {
		if phase != v1.PodSucceeded {
			return false
		}
	}
	return true
}

func (coll StatusCollect) isAllRunning() bool {
	for _, phase := range coll.phases {
		if phase != v1.PodRunning {
			return false
		}
	}
	return true
}

func (coll StatusCollect) haveFailed() bool {
	for _, phase := range coll.phases {
		if phase == v1.PodFailed {
			return true
		}
	}
	return false
}

func (coll StatusCollect) havePending() bool {
	for _, phase := range coll.phases {
		if phase == v1.PodPending {
			return true
		}
	}
	return false
}

// pod是否全是pulling image
func isAllPodPulling(pods *v1.PodList) (*bool, error) {
	if pods == nil || len(pods.Items) < 1 {
		return nil, errors.New("no pod found")
	}
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return nil, err
	}
	namespace := pods.Items[0].Namespace
	for _, pod := range pods.Items {
		events, err := client.CoreV1().Events(namespace).List(context.TODO(), v12.ListOptions{
			FieldSelector: "involvedObject.name=" + pod.Name,
		})
		if err != nil {
			return nil, err
		}
		if len(events.Items) < 1 {
			return nil, errors.New("pod:" + pod.Name + " events not found")
		}
		lastEvent := events.Items[len(events.Items)-1]
		if strings.ToLower(lastEvent.Reason) != "pulling" || !strings.ContainsAny(lastEvent.Message, "Pulling image ") {
			return util.ToPointer(false), nil
		}
	}
	return util.ToPointer(true), nil

}
