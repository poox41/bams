-- 创建工作台支持api方式
ALTER TABLE t_dcs_data_workspace ADD COLUMN data_source_type VARCHAR ( 24 ) NOT NULL DEFAULT 'directory' COMMENT 'directory数据目录、api远程接口';

