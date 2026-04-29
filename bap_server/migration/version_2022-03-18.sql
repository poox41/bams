-- 任务表增加任务名称
ALTER TABLE t_cms_task ADD task_name VARCHAR (255) DEFAULT ''  NULL COMMENT '任务名称';
-- 组件表新增框架类型和模板地址
ALTER TABLE t_mds_component ADD framework_id VARCHAR (255) NULL COMMENT '组件所属AI框架';
ALTER TABLE t_mds_component ADD path VARCHAR (255) NOT NULL COMMENT '组件存放位置';
