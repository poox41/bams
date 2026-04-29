/*增加租户角色*/
ALTER TABLE `dap`.`space_user`
    ADD space_role_id BIGINT DEFAULT 2 NOT NULL COMMENT '租户角色id';

ALTER TABLE `dap`.`space`
    ADD task_count INT DEFAULT 0 NULL COMMENT '任务数';

/*重构setting sql*/
INSERT INTO `dap`.`t_cms_settings` (id, created_at, updated_at, deleted_at, deleted, config_type, config_key, config_value,
                            used_value, `desc`)
VALUES (uuid(), 1644386269.65593, 1644400761.22287, 1644386269.65593, 0, 'theme', 'left_color_hover', '#41464D', '0', null),
       (uuid(),1644386269.61387, 1644400761.21187, 1644386269.6149, 0, 'theme', 'left_color', '#373b41', '0', null),
       (uuid(),1644386269.63607, 1644400761.21688, 1644386269.63607, 0, 'theme', 'show_child_system', 'false', '0', null),
       (uuid(),1644386269.57291, 1644400761.20087, 1644386269.57291, 0, 'theme', 'ico',
        '/v1/blobs/static/theme/dap_logo_blue.png', '0', null),
       (uuid(),1644386269.55288, 1644400761.19587, 1644386269.55288, 0, 'theme', 'logo',
        '/v1/blobs/static/theme/DAP-Horizontal-Light.png', '0', null),
       (uuid(),1644386269.59324, 1644400761.20686, 1644386269.59324, 0, 'theme', 'header_color', '#373B40', '0', null),
       (uuid(),1644386269.52488, 1644400761.18789, 1644386269.52488, 0, 'theme', 'platform_name', 'DaoCloud AI Platform', '0',
        null);

/*初始化配额规格*/
INSERT INTO `dap`.`t_cms_quota_specification` (created_at, updated_at, deleted_at, deleted, name, cpu, memory, gpu,
                                       `desc`)
VALUES (1644804683.36833, 1644804683.36833, 1644804683.36833, 0, '最小配置', 1, 1, 0, '适用于NoteBook下简单代码调试'),
       (1644804683.36833, 1644804683.36833, 1644804683.36833, 0, '训练配置', 1, 4, 1, '适用于基于图像数据的模型训练任务');

/*初始化两个角色*/
INSERT INTO `dap`.`t_ucs_role` (created_at, updated_at, deleted_at, deleted, id, role_name, role_code, is_available)
VALUES (1644546950.85576, 1644982016.18442, 1644546950.85577, 0, 2, '租户成员', 'space_member', 1);

/*初始化租户成员角色*/
INSERT INTO `dap`.`t_ucs_role_permission_rel` (created_at, updated_at, deleted_at, deleted, role_id, permission_id)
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
       (1644546950.86606, 1644546950.86607, 1644546950.86607, 0, 2, '2-2-1'),
       ;

ALTER TABLE `dap`.`t_ucs_role`
CHANGE COLUMN `role_name` `role_name` VARCHAR(255) CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_bin' NOT NULL DEFAULT '' COMMENT '角色名' ;

ALTER TABLE `dap`.`t_cms_quota_specification`
CHANGE COLUMN `name` `name` VARCHAR(255) CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_bin' NOT NULL DEFAULT '' COMMENT '名称' ;
