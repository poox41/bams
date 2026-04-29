package task

import (
	"bytes"
	"dap-scheduler/internal/dao/task"
	task2 "dap-scheduler/internal/model/task"
	"encoding/json"
	"errors"
	"net/http"
	"strconv"
)

var callBackService = &CallBackService{}

func GetCallBackService() *CallBackService {
	return callBackService
}

type CallBackService struct {
}

func (service CallBackService) StatusCall(taskId string, oldStatus string, newStatus string) error {
	taskInfo, err := task.GetTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	if taskInfo.CallbackUrl == nil {
		return nil
	}
	call := task2.CallBackModel{
		TaskId:    taskId,
		OldStatus: oldStatus,
		NewStatus: newStatus,
	}
	bodyBytes, err := json.Marshal(call)
	if err != nil {
		return err
	}
	response, err := http.Post(*taskInfo.CallbackUrl, "application/json", bytes.NewBuffer(bodyBytes))
	if err != nil {
		return errors.New("call back failed. taskId:" + taskId + " url:" + *taskInfo.CallbackUrl + "." + err.Error())
	}
	if response.StatusCode != 200 {
		return errors.New("call back failed. taskId:" + taskId + " url:" + *taskInfo.CallbackUrl + " code:" + strconv.Itoa(response.StatusCode))
	}
	return nil
}
