-- job表增加类型字段来区分训练任务和压缩任务
/* 11:01:24 dap-yanshi dap */ ALTER TABLE `job` ADD `job_type` VARCHAR(64)  NULL  DEFAULT 'train'  COMMENT '任务类型'  AFTER `deleted`;

-- 模型压缩版本表增加数据集id
/* 16:40:27 dap-yanshi dap */ ALTER TABLE `model_compress_version` ADD `dataset_id` VARCHAR(36)  NULL  DEFAULT NULL  COMMENT '数据集id';
/* 17:41:59 dap-yanshi dap */ ALTER TABLE `model_compress_version` ADD `namespace` VARCHAR(128)  NULL  DEFAULT NULL  COMMENT '项目组namespace';
/* 17:41:37 dap-yanshi dap */ ALTER TABLE `model_compress_version` ADD `space_id` VARCHAR(36)  NULL  DEFAULT NULL  COMMENT '项目组id';
/* 21:47:24 dap-yanshi dap */ ALTER TABLE `model_compress_version` ADD `model_compression` DOUBLE  NULL  DEFAULT NULL  COMMENT '模型压缩率';
/* 21:45:49 dap-yanshi dap */ ALTER TABLE `model_compress_version` ADD `model_accuracy` DOUBLE  NULL  DEFAULT NULL  COMMENT '模型准确率';
/* 21:44:32 dap-yanshi dap */ ALTER TABLE `model_compress_version` ADD `model_precision` DOUBLE  NULL  DEFAULT NULL  COMMENT '模型精确率';

/* 16:08:19 dap-yanshi dap */ ALTER TABLE `model_compress_version` ADD `start_time` DATETIME  NULL  COMMENT '压缩任务开始时间';
/* 16:08:51 dap-yanshi dap */ ALTER TABLE `model_compress_version` ADD `end_time` DATETIME  NULL  COMMENT '压缩任务结束时间';

/* 21:20:28 dap-yanshi dap */ ALTER TABLE `serving` ADD `server_framework` VARCHAR(64)  NULL  DEFAULT 'tf_serving'  COMMENT '部署框架';
/* 21:19:49 dap-yanshi dap */ ALTER TABLE `serving` ADD `origin_model_id` VARCHAR(36)  NULL  DEFAULT NULL  COMMENT '部署模型来源id';
/* 21:19:26 dap-yanshi dap */ ALTER TABLE `serving` ADD `origin_model_type` VARCHAR(36)  NULL  DEFAULT 'model_version'  COMMENT '部署模型来源';
/* 21:45:49 dap-yanshi dap */ ALTER TABLE `train` ADD `model_accuracy` DOUBLE  NULL  DEFAULT NULL  COMMENT '模型准确率';
/* 21:44:32 dap-yanshi dap */ ALTER TABLE `train` ADD `model_precision` DOUBLE  NULL  DEFAULT NULL  COMMENT '模型精确率';


-- 12.1

ALTER TABLE `serving` ADD `origin_model_type` VARCHAR(36)  NULL  DEFAULT 'other'  COMMENT '模型来源类型';
ALTER TABLE `serving` ADD `origin_model_id` VARCHAR(36)  NULL  DEFAULT NULL  COMMENT '模型来源id';
ALTER TABLE `serving` ADD `server_framework` VARCHAR(36)  NULL  DEFAULT 'tf_serving'  COMMENT '部署框架';
ALTER TABLE `serving` ADD `detect_url` VARCHAR(512)  NULL  DEFAULT NULL  COMMENT '模型推理路由';

-- 新增工作台类型，区分不同功能模块创建的工作台
ALTER TABLE `dap`.`algorithm_workbench` ADD COLUMN `workbench_type` VARCHAR(36) NULL DEFAULT 'algorithm' COMMENT "工作台类型";


