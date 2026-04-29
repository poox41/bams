-- 预训练模型配置
INSERT INTO t_cms_settings (created_at, updated_at, deleted_at, deleted, id, config_type, config_key, config_value, used_value, `desc`)
VALUES
(1648883625.24728, 1648883625.24728, 1648883625.24728, 0, '22ee5479-b84b-4af4-a131-42467ea3eb95', 'Pretraining_Model_Yolov5', 'yolov5s_test', '/nfs/dap/data/.pretraining_model/yolov5/yolov5s_test.pt', null, 'yolov5s.pt的预训练模型文件');


INSERT INTO t_cms_category (created_at, updated_at, deleted_at, deleted, id, `name`, code, depth, order_id, remark, parent_id)
VALUES (1659004765.96919, 1659004765.96919, 1659004765.96919, 0, 14, '图像检测验证', 'TXJC0003', 0, 0, '', 5);