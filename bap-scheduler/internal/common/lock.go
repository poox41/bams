package common

import (
	"dap-scheduler/internal/dao/common"
	"errors"
)

type BizLock struct {
	lockKey string
}

func GetBizLock(lockKey *string) (*BizLock, error) {
	if lockKey == nil || 0 == len(*lockKey) {
		return nil, errors.New("lockKey should not be empty")
	}
	return &BizLock{
		lockKey: *lockKey,
	}, nil
}

func (receiver *BizLock) TryLock() bool {
	_, err := common.CreateLock(&receiver.lockKey)
	if err != nil {
		return false
	}
	return true
}

func (receiver *BizLock) UnLock() error {
	err := common.DeleteLock(&receiver.lockKey)
	if err != nil {
		return errors.New(receiver.lockKey + " unlock failed." + err.Error())
	}
	return nil
}
