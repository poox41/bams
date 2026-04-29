-- 2022/1/26 bug修复 大小写敏感字段

ALTER TABLE `dap`.`t_dcs_annotation_files`
CHANGE COLUMN `name` `name` VARCHAR(255) CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_bin' NOT NULL DEFAULT '' COMMENT '资源名' ;

ALTER TABLE `dap`.`t_dcs_data_workspace`
CHANGE COLUMN `name` `name` VARCHAR(128) CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_bin' NOT NULL COMMENT '数据工作区名称' ;

ALTER TABLE `dap`.`t_dcs_dataset`
CHANGE COLUMN `name` `name` VARCHAR(45) CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_bin' NOT NULL COMMENT '数据集名称' ;

ALTER TABLE `dap`.`t_tag_group`
CHANGE COLUMN `label_group_name` `label_group_name` VARCHAR(255) CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_bin' NOT NULL COMMENT '标签组名称' ;

ALTER TABLE `dap`.`t_tag_label`
CHANGE COLUMN `label_name` `label_name` VARCHAR(255) CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_bin' NOT NULL COMMENT '标签名称' ;
