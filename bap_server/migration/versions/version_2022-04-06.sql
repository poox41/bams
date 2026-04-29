-- 更改模型服务名称数据编码
ALTER TABLE `dap`.`t_mrs_model_service`
CHANGE COLUMN `name` `name` VARCHAR(128) CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_bin' NOT NULL COMMENT '模型服务名称' ;
