package crontask

import (
	"dap-scheduler/internal/global"
	"dap-scheduler/internal/service/order"
	"dap-scheduler/internal/service/status"
	"strconv"

	"github.com/robfig/cron/v3"
)

func CronInit() (*cron.Cron, error) {
	c := cron.New()
	// Add Task Order cron
	orderTaskEntryId, err := c.AddFunc("@every 5s", order.HandleTaskOrder)
	if err != nil {
		return nil, err
	}
	global.Logger.Info("add 'task order' cron job,entryId:" + strconv.Itoa(int(orderTaskEntryId)))
	//
	updateHandler := status.UpdateHandler{}
	updateEntryId, err := c.AddFunc("@every 5s", updateHandler.HandleUpdateStatus)
	if err != nil {
		return nil, err
	}
	global.Logger.Info("add 'update status' cron job,entryId:" + strconv.Itoa(int(updateEntryId)))
	c.Start()
	return c, nil
}
