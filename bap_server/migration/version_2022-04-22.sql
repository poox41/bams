-- 预训练模型配置
INSERT INTO t_cms_settings (created_at, updated_at, deleted_at, deleted, id, config_type, config_key, config_value, used_value, `desc`)
VALUES
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, '43ddbd16-bf8a-11ec-9785-2e3b8a4eb535', 'Pretraining_Model_Yolov5', 'yolov5s', '/nfs/dap/data/.pretraining_model/yolov5/yolov5s.pt', null, 'yolov5s.pt的预训练模型文件'),
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, '43ddc508-bf8a-11ec-9785-2e3b8a4eb535', 'Pretraining_Model_Yolov5', 'yolov5m', '/nfs/dap/data/.pretraining_model/yolov5/yolov5m.pt', null, 'yolov5m.pt的预训练模型文件'),
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, '43ddc727-bf8a-11ec-9785-2e3b8a4eb535', 'Pretraining_Model_Yolov5', 'yolov5l', '/nfs/dap/data/.pretraining_model/yolov5/yolov5l.pt', null, 'yolov5l.pt的预训练模型文件'),
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, '43ddc940-bf8a-11ec-9785-2e3b8a4eb535', 'Pretraining_Model_Yolov5', 'yolov5x', '/nfs/dap/data/.pretraining_model/yolov5/yolov5x.pt', null, 'yolov5x.pt的预训练模型文件');

-- 更新默认角色名称
UPDATE t_ucs_role t SET t.role_name = '项目组管理员' WHERE t.id = 1
UPDATE t_ucs_role t SET t.role_name = '项目组成员' WHERE t.id = 2