SET NAMES utf8mb4;
/*重构setting sql*/
INSERT INTO t_cms_settings (created_at, updated_at, deleted_at, deleted, id, config_type, config_key, config_value, used_value, `desc`) VALUES
(1645783331.41652, 1652256612.43364, 1645783331.41652, 0, '07c7fca8-1d72-4e07-9602-f4706011e2df', 'PLATFORM_RESOURCES', 'CPU', '1024', '92.00', null),
(1648883625.16675, 1648883625.16675, 1648883625.16675, 0, '0a73398d-8789-48fd-ad4c-6ec645deb28b', 'MODEL_CONFIG', 'yolov5m', 'models/yolov5m.yaml', null, 'yolov5m.pt的模型配置文件'),
(1644386269.65593, 1644400761.22287, 1644386269.65593, 0, '10b31cc1-b62b-431a-992f-bb4d5955abb1', 'theme', 'left_color_hover', '#41464D', '0', null),
(1644386269.61387, 1644400761.21187, 1644386269.6149, 0, '22a9b506-6fb3-47d0-b691-853aa20e68b5', 'theme', 'left_color', '#373b41', '0', null),
(1644386269.63607, 1644400761.21688, 1644386269.63607, 0, '3520c7fe-0aef-443d-a9fc-9af2d14e1cfb', 'theme', 'show_child_system', 'false', '0', null),
(1644386269.57291, 1644400761.20087, 1644386269.57291, 0, '389640cb-3635-48f8-9568-8dcf7580e93c', 'theme', 'ico', '/v1/blobs/static/theme/dap_logo_blue.png', '0', null),
(1645783351.67791, 1652256612.43364, 1645783351.67791, 0, '3ddb29d2-2391-4f42-9000-ef8e1b4b24cb', 'PLATFORM_RESOURCES', 'GPU', '1024', '128.0000000000', null),
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, '43ddbd16-bf8a-11ec-9785-2e3b8a4eb535', 'Pretraining_Model_Yolov5', 'yolov5s', '/nfs/dap/data/.pretraining_model/yolov5/yolov5s.pt', null, 'yolov5s.pt的预训练模型文件'),
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, '43ddc508-bf8a-11ec-9785-2e3b8a4eb535', 'Pretraining_Model_Yolov5', 'yolov5m', '/nfs/dap/data/.pretraining_model/yolov5/yolov5m.pt', null, 'yolov5m.pt的预训练模型文件'),
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, '43ddc727-bf8a-11ec-9785-2e3b8a4eb535', 'Pretraining_Model_Yolov5', 'yolov5l', '/nfs/dap/data/.pretraining_model/yolov5/yolov5l.pt', null, 'yolov5l.pt的预训练模型文件'),
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, '43ddc940-bf8a-11ec-9785-2e3b8a4eb535', 'Pretraining_Model_Yolov5', 'yolov5x', '/nfs/dap/data/.pretraining_model/yolov5/yolov5x.pt', null, 'yolov5x.pt的预训练模型文件'),
(1644386269.55288, 1644400761.19587, 1644386269.55288, 0, '60952776-04a6-4d4d-b1cc-c763ca38e88c', 'theme', 'logo', '/v1/blobs/static/theme/DAP-Horizontal-Light.png', '0', null),
(1648883625.12864, 1648883625.12864, 1648883625.12864, 0, '6677dc0d-21ae-4ec9-ad4b-e807628c5e9a', 'MODEL_CONFIG', 'yolov5s', 'models/yolov5s.yaml', null, 'yolov5s.pt的模型配置文件'),
(1645783337.65417, 1652256612.43364, 1645783337.65511, 0, '719d56ce-b7c4-4fc0-aa77-761b72890e1f', 'PLATFORM_RESOURCES', 'MEMORY', '1024', '118.00', null),
(1644386269.59324, 1644400761.20686, 1644386269.59324, 0, '85714f40-c675-41c7-9b32-13d379099df7', 'theme', 'header_color', '#373B40', '0', null),
(1644386269.52488, 1644400761.18789, 1644386269.52488, 1, '933592d7-da84-406f-95f4-40828dc87811', 'theme', 'platform_name', 'DaoCloud AI Platform', '0', null),
(1648883625.20659, 1648883625.20659, 1648883625.20659, 0, '979c68d8-e897-485e-bf16-3f9c1d386685', 'MODEL_CONFIG', 'yolov5l', 'models/yolov5l.yaml', null, 'yolov5l.pt的模型配置文件'),
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, 'cbba19a3-7474-46a1-9d3e-de1e79a48a66', 'MODEL_CONFIG', 'yolov5x', 'models/yolov5x.yaml', null, 'yolov5x.pt的模型配置文件'),
(1644386269.52488, 1644400761.18789, 1644386269.52488, 0, 'ed17aa12-99d1-11ec-83a2-9e7545bb420e', 'AUDIT_LOG', 'OPEN_STATUS', 'OPEN', '0', null),
(1644386269.52488, 1644400761.18789, 1644386269.52488, 0, 'ed17bb12-99d1-11ec-83a2-9e7545bb420e', 'PERMISSION', 'OPEN_STATUS', 'OPEN', '0', null);


/*初始化配额规格*/
INSERT INTO `t_cms_quota_specification` (created_at, updated_at, deleted_at, deleted, name, cpu, memory, gpu,
                                       `desc`)
VALUES (1644804683.36833, 1644804683.36833, 1644804683.36833, 0, '最小配置', 1, 1, 0, '适用于NoteBook下简单代码调试'),
       (1644804683.36833, 1644804683.36833, 1644804683.36833, 0, '训练配置', 1, 4, 1, '适用于基于图像数据的模型训练任务');

/*初始化两个角色*/
INSERT INTO `t_ucs_role` (created_at, updated_at, deleted_at, deleted, id, role_name, role_code, is_available,mode)
VALUES (1644546950.85576, 1644982016.18442, 1644546950.85577, 0, 2, '租户成员', 'space_member', 1,"readwrite");

/*初始化租户成员角色*/
INSERT INTO `t_ucs_role_permission_rel` (created_at, updated_at, deleted_at, deleted, role_id, permission_id)
VALUES (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-2'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-2-1'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-2-2'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-3'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-3-1'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-4'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-4-1'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-5'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-5-1'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '1-5-2'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '2'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '2-1'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '2-1-1'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '2-2'),
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '2-2-1')
       ;


/* 组件服务的初始化sql */
INSERT INTO `t_cms_micro_service` (`created_at`, `updated_at`, `deleted_at`, `deleted`, `id`, `service_name`, `service_host`, `service_type`, `is_disable`, `desc`)
VALUES
        (0, 0, 0, 0, '57492374-79fa-11ec-9785-2e3b8a4eb535', 'complat', '10.70.12.11:31110', 'father', 0, 'complat主容器服务'),
        (0, 0, 0, 0, '641cf44b-79fa-11ec-9785-2e3b8a4eb535', 't_img_detect', '10.70.12.11:31113', 'child', 0, 'com_mark标注服务'),
        (0, 0, 0, 0, '641cf44b-79fa-11ec-9785-2e3b8a4eb536', 't_text_detect', '10.70.12.11:31113', 'child', 0, 'com_mark标注服务'),
        (0, 0, 0, 0, '641f910a-79fa-11ec-9785-2e3b8a4eb535', 't_img_enhancement', '10.70.12.11:31112', 'child', 0, 'com_imgenhance图像增强服务'),
        (0, 0, 0, 0, '641f910a-79fa-11ec-9785-2e3b8a4eb537', 't_img_classification', '10.70.12.11:31113', 'child', 0, 'com_mark标注服务'),
        (0, 0, 0, 0, '641f910a-79fa-11ec-9785-2e3b8a4eb538', 't_video_draw_frame', '10.70.12.11:31115', 'child', 0, 'video-frame视频抽帧服务'),
        (0, 0, 0, 0, '641f910a-79fa-11ec-9785-2e3b8a4eb548', 't_batch_img_enhancement', '10.70.12.11:31111', 'child', 0, 'com_batch_imgenhance批量图像增强服务'),
        (0, 0, 0, 0, '641f910a-79fa-11ec-9785-2e3b8a4eb558', 't_visual', '10.70.12.11:31114', 'child', 0, 'visual可视化服务'),
        (0, 0, 0, 0, '641f910a-79fa-11ec-9785-2e3b8a4eb539', 't_text_classification', '10.70.12.11:31113', 'child', 0, 'com_mark标注服务'),
	    (0, 0, 0, 0, '641f910a-79fa-11ec-9785-2e3b8a4eb551', 'dap', '10.70.12.11:8081', 'system', 0, 'dap-gateway地址');

