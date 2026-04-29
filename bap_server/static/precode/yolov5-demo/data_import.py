import os
import yaml


class DatasetImport:
    def __init__(self):
        """图像检测数据导入"""

    def run(self, dataset_path):
        """获取数据集
        @dataset_path: yaml文件目录，里面保存了训练、验证、测试的地址
        """
        dataset_path = dataset_path + '/dataset.yaml'
        if not os.path.exists(dataset_path):
            raise RuntimeError("dataset path not found")
        else:
            with open(dataset_path, errors='ignore') as f:
                file = yaml.safe_load(f)
                train_path = file['train']
                val_path = file['val']
                test_path = file['test']
                return train_path, val_path, test_path