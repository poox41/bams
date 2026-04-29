/*创建增强任务表*/
CREATE TABLE `dap`.`t_dcs_enhancement_task` (
  `id` VARCHAR(255) NOT NULL COMMENT '任务id',
  `space_id` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '命名空间id',
  `user_id` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '用户id',
  `data_workspace_id` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '工作区id',
  `status` VARCHAR(45) NOT NULL DEFAULT '' COMMENT '任务状态',
  `total` INT NOT NULL DEFAULT 0 COMMENT '图片总数',
  `enhanced` INT NOT NULL DEFAULT 0 COMMENT '已增强图片数量',
  `deleted` TINYINT NOT NULL,
  `deleted_at` DOUBLE NOT NULL,
  `created_at` DOUBLE NOT NULL,
  `updated_at` DOUBLE NOT NULL,
  PRIMARY KEY (`id`));

/*创建增强图片表*/
CREATE TABLE `dap`.`t_dcs_enhancement_picture` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '图片名',
  `path` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '图片原路径',
  `enhancement_path` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '图片增强后路径',
  `index` INT NOT NULL DEFAULT 0 COMMENT '图片在任务图片中的索引',
  `enhancement_info` JSON NOT NULL COMMENT '增强信息',
  `is_enhanced` TINYINT NOT NULL DEFAULT 0 COMMENT '是否已增强',
  `enhancement_task_id` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '增强任务id',
  `deleted` TINYINT NOT NULL DEFAULT 0 COMMENT '是否已删除',
  `deleted_at` DOUBLE NOT NULL,
  `created_at` DOUBLE NOT NULL,
  `updated_at` DOUBLE NOT NULL,
  PRIMARY KEY (`id`));
