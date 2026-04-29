-- 更改标注任务标签名数据编码
ALTER TABLE `dap`.`t_dcs_annotation_labels`
CHANGE COLUMN `name` `name` VARCHAR(255) CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_bin' NOT NULL COMMENT '标签名称' ;
