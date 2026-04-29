package admin

import (
	"strconv"

	"github.com/daocloud/dap-base/internal/model"
	"github.com/daocloud/dap-base/internal/pkg/core"
)

type SearchData struct {
	Username string // 用户名
}

func (s *service) Count(ctx core.Context, searchData *SearchData) (count int64, err error) {
	var c int64
	db := s.db.GetDbW().WithContext(ctx.RequestContext())
	q := db.Model(&model.Admin{})
	if searchData.Username != "" {
		q = q.Where("username = ?", searchData.Username)
	}
	err = q.Count(&c).Error
	return
}

func (s *service) PageList(ctx core.Context, searchData *SearchData) (listData []*model.Admin, err error) {

	db := s.db.GetDbW().WithContext(ctx.RequestContext())

	page, _ := strconv.Atoi(ctx.Request().URL.Query().Get("page"))
	if page == 0 {
		page = 1
	}

	limit, _ := strconv.Atoi(ctx.Request().URL.Query().Get("limit"))
	switch {
	case limit > 100:
		limit = 100
	case limit <= 0:
		limit = 10
	}
	offset := (page - 1) * limit
	q := db.Model(&model.Admin{})
	if searchData.Username != "" {
		q = q.Where("username = ?", searchData.Username)
	}
	err = q.Offset(offset).Limit(limit).Find(&listData).Error
	s.Count(ctx, searchData)
	return
}
