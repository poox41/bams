package admin

import (
	"github.com/daocloud/dap-base/internal/model"
	"github.com/daocloud/dap-base/internal/pkg/core"
	"github.com/daocloud/dap-base/internal/storage"
)

type Service interface {
	PageList(ctx core.Context, searchData *SearchData) (listData []*model.Admin, err error)
	Count(ctx core.Context, searchData *SearchData) (count int64, err error)
}

type service struct {
	db storage.Repo
}

func New(db storage.Repo) Service {
	return &service{
		db: db,
	}
}
