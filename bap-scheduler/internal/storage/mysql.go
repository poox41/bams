package storage

import (
	"fmt"
	"time"

	"dap-scheduler/config"
	"dap-scheduler/internal/model/common"
	"dap-scheduler/internal/model/task"
	"dap-scheduler/pkg/errors"

	"gorm.io/driver/mysql"
	"gorm.io/gorm"
	"gorm.io/gorm/schema"
)

var (
	Db *gorm.DB
)

type Repo interface {
	i()
	GetDbR() *gorm.DB
	GetDbW() *gorm.DB
	DbRClose() error
	DbWClose() error
}

type dbRepo struct {
	DbR *gorm.DB
	DbW *gorm.DB
}

func New() (Repo, error) {
	cfg := config.Get().MySQL

	// 没有读写分离先只初始化一次
	// dbr, err := dbConnect(cfg.Read.User, cfg.Read.Pass, cfg.Read.Addr, cfg.Read.Name)
	// if err != nil {
	// 	return nil, err
	// }

	dbw, err := dbConnect(cfg.WriteDSN)
	if err != nil {
		return nil, err
	}

	if !dbw.Migrator().HasTable(&task.Task{}) {
		if err := dbw.Set("gorm:table_options", "ENGINE=InnoDB CHARSET=utf8mb4").Migrator().CreateTable(&task.Task{}); err != nil {
			panic(err)
		}
	}
	if !dbw.Migrator().HasTable(&task.TaskOrder{}) {
		if err = dbw.Set("gorm:table_options", "ENGINE=InnoDB CHARSET=utf8mb4").Migrator().CreateTable(&task.TaskOrder{}); err != nil {
			panic(err)
		}
	}
	if !dbw.Migrator().HasTable(&task.DeploymentTask{}) {
		if err = dbw.Set("gorm:table_options", "ENGINE=InnoDB CHARSET=utf8mb4").Migrator().CreateTable(&task.DeploymentTask{}); err != nil {
			panic(err)
		}
	}
	if !dbw.Migrator().HasTable(&task.JobTask{}) {
		if err = dbw.Set("gorm:table_options", "ENGINE=InnoDB CHARSET=utf8mb4").Migrator().CreateTable(&task.JobTask{}); err != nil {
			panic(err)
		}
	}
	if !dbw.Migrator().HasTable(&task.K8sDispatch{}) {
		if err = dbw.Set("gorm:table_options", "ENGINE=InnoDB CHARSET=utf8mb4").Migrator().CreateTable(&task.K8sDispatch{}); err != nil {
			panic(err)
		}
	}
	if !dbw.Migrator().HasTable(&common.DbLock{}) {
		if err = dbw.Set("gorm:table_options", "ENGINE=InnoDB CHARSET=utf8mb4").Migrator().CreateTable(&common.DbLock{}); err != nil {
			panic(err)
		}
	}

	Db = dbw
	return &dbRepo{
		DbR: dbw,
		DbW: dbw,
	}, nil
}

func (d *dbRepo) i() {}

func (d *dbRepo) GetDbR() *gorm.DB {
	return d.DbR
}

func (d *dbRepo) GetDbW() *gorm.DB {
	return d.DbW
}

func (d *dbRepo) DbRClose() error {
	sqlDB, err := d.DbR.DB()
	if err != nil {
		return err
	}
	return sqlDB.Close()
}

func (d *dbRepo) DbWClose() error {
	sqlDB, err := d.DbW.DB()
	if err != nil {
		return err
	}
	return sqlDB.Close()
}

func dbConnect(dsn string) (*gorm.DB, error) {
	db, err := gorm.Open(mysql.Open(dsn), &gorm.Config{
		DisableAutomaticPing:                     true,
		DisableForeignKeyConstraintWhenMigrating: true,
		NamingStrategy: schema.NamingStrategy{
			TablePrefix:   "t_",
			SingularTable: true,
		},
		//Logger: logger.Default.LogMode(logger.Info), // 日志配置
	})

	if err != nil {
		return nil, errors.Wrap(err, fmt.Sprintf("[db connection failed] dsn: %s", dsn))
	}

	db.Set("gorm:table_options", "CHARSET=utf8mb4")

	cfg := config.Get().MySQL.Base

	sqlDB, err := db.DB()
	if err != nil {
		return nil, err
	}

	// 设置连接池 用于设置最大打开的连接数，默认值为0表示不限制.设置最大的连接数，可以避免并发太高导致连接mysql出现too many connections的错误。
	sqlDB.SetMaxOpenConns(cfg.MaxOpenConn)

	// 设置最大连接数 用于设置闲置的连接数.设置闲置的连接数则当开启的一个连接使用完成后可以放在池里等候下一次使用。
	sqlDB.SetMaxIdleConns(cfg.MaxIdleConn)

	// 设置最大连接超时
	sqlDB.SetConnMaxLifetime(time.Minute * time.Duration(cfg.ConnMaxLifeTime))

	// 使用插件
	db.Use(&TracePlugin{})

	return db, nil
}
