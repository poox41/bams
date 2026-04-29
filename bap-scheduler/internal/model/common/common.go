package common

import "time"

type DbLock struct {
	LockKey    string
	CreateTime time.Time
}

func (dbLock *DbLock) TableName() string {
	return "db_lock"
}
