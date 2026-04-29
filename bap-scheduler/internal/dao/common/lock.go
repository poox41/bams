package common

import (
	"dap-scheduler/internal/model/common"
	"dap-scheduler/internal/storage"
	"errors"
	"time"

	"gorm.io/gorm"
	"gorm.io/gorm/logger"
)

// CreateLock 尝试向数据库中插入数据，LockKey应为唯一索引
func CreateLock(lockKey *string) (*common.DbLock, error) {
	dbLock := common.DbLock{
		LockKey:    *lockKey,
		CreateTime: time.Now(),
	}
	newDb := storage.Db.Session(&gorm.Session{
		Logger: storage.Db.Logger.LogMode(logger.Silent),
	})
	if err := newDb.Create(dbLock).Error; err != nil {
		return nil, err
	}
	return &dbLock, nil
}

func DeleteLock(lockKey *string) error {
	result := storage.Db.Where("lock_key = ?", lockKey).Delete(&common.DbLock{})
	if result.Error != nil {
		return result.Error
	}
	if result.RowsAffected < 1 {
		return errors.New("delete lock failed")
	}
	return nil
}
