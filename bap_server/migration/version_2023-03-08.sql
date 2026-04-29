-- 角色表新增mode字段记录filebrowser权限
ALTER TABLE t_ucs_role ADD COLUMN mode varchar(16) DEFAULT NULL COMMENT '扩展字段 文件系统权限:readonly/readwrite'