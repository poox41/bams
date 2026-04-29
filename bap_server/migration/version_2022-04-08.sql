INSERT INTO t_cms_settings (created_at, updated_at, deleted_at, deleted, id, config_type, config_key, config_value, used_value, desc)
VALUES  (1648883625.16675, 1648883625.16675, 1648883625.16675, 0, '0a73398d-8789-48fd-ad4c-6ec645deb28b', 'MODEL_CONFIG', 'yolov5m', 'models/yolov5m.yaml', null, 'yolov5m.pt的模型配置文件'),
        (1648883625.12864, 1648883625.12864, 1648883625.12864, 0, '6677dc0d-21ae-4ec9-ad4b-e807628c5e9a', 'MODEL_CONFIG', 'yolov5s', 'models/yolov5s.yaml', null, 'yolov5s.pt的模型配置文件'),
        (1648883625.20659, 1648883625.20659, 1648883625.20659, 0, '979c68d8-e897-485e-bf16-3f9c1d386685', 'MODEL_CONFIG', 'yolov5l', 'models/yolov5l.yaml', null, 'yolov5l.pt的模型配置文件'),
        (1648883625.24728, 1648883625.24728, 1648883625.24728, 0, 'cbba19a3-7474-46a1-9d3e-de1e79a48a66', 'MODEL_CONFIG', 'yolov5x', 'models/yolov5x.yaml', null, 'yolov5x.pt的模型配置文件');

-- 组件表新增组件版本/组件模板文件ID/租户ID
ALTER TABLE t_mds_component ADD version varchar(45)  not null comment '组件版本';
ALTER TABLE t_mds_component ADD file_id varchar(255) not null comment '组件模板文件ID';
ALTER TABLE t_mds_component ADD space_id varchar(255) not null comment '租户id';
ALTER TABLE t_mds_component ADD is_public varchar(32)  not null comment '组件是否公开';

-- 组件分类库增加分类
INSERT INTO t_cms_category (created_at, updated_at, deleted_at, deleted, id, `name`, code, depth, order_id, remark, parent_id)
VALUES (1646894308, 1646894308, 1646894308, 0, 10, '数据导入', 'SJDR0001', 0, 0, '', 2),
       (1646894308, 1646894308, 1646894308, 0, 11, '数据分割', 'SJFG0001', 0, 0, '', 2),
       (1646894308, 1646894308, 1646894308, 0, 12, '数据转换', 'SJZH0001', 0, 0, '', 2),
       (1646894308, 1646894308, 1646894308, 0, 13, '图像分类验证', 'TXFL0003', 0, 0,	'', 5);
