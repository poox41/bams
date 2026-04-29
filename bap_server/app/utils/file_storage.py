import glob
import logging
import os
import shutil
from flask import g
from contextlib import contextmanager

from app.config.common import config

LOG = logging.getLogger(__name__)


class FileStorage:
    def __init__(self):
        self.file_storage = None
        self.base_path = None
        self.get_storage()

    def get_storage(self, storage=config.DATA_STORAGE, storage_path=config.DATA_STORAGE_PATH):
        if storage == "NFS":
            if not storage_path:
                LOG.error("STORAGE_PATH error : ", storage_path)
            self.file_storage = NfsFileStorage()
            LOG.info("file storage is %s", storage)
        else:
            # 默认LOCAL
            self.file_storage = BaseFileStorage()


class BaseFileStorage:
    def read(self, path):
        """
        读取文件中的数据
        :param path:
        :return:
        """
        pass

    def copy_dir(self, source_path, target_path):
        """
        文件夹的拷贝
        :param source_path: 相对路径
        :param target_path: 相对路径
        :return:
        """

        pass

    def copy(self, source_path, target_path):
        """
        单个文件的拷贝
        :param source_path:
        :param target_path:
        :return:
        """
        pass

    def write(self, path, file_context):
        """
        向文件中写入数据
        :param path:
        :param file_context:
        :return:
        """
        pass

    def delete(self, path):
        """
        递归删除文件或文件夹
        :param path:
        :return:
        """
        pass


class NfsFileStorage(BaseFileStorage):
    def read_file(self, path, mode="r"):
        path = path_hijack(path)
        return open(path, mode)

    def write_file(self, path, mode="w"):
        return open(path, mode)

    def storage_type(self):
        return "nfs"

    def exists(self, path):
        """检查文件或目录是否存在"""
        return os.path.exists(path)

    def dirname(self, path):
        return os.path.dirname(path)

    def basename(self, path):
        return os.path.basename(path)

    def join(self, path, *p):
        return os.path.join(path, *p)

    def isdir(self, path):
        return os.path.isdir(path)

    def scandir(self, path):
        return os.scandir(path)

    def copy_dir(self, source_path, target_path):
        shutil.copytree(source_path, target_path)

    def copy(self, source_path, target_path):
        shutil.copyfile(source_path, target_path)

    def move(self, source_path, target_path):
        shutil.move(source_path, target_path)

    def makedirs(self, path, ignore_errors=False):
        """创建目录"""
        os.makedirs(path, exist_ok=ignore_errors)

    def delete(self, path, ignore_errors=False, is_file=False):
        if is_file:
            os.remove(path)
        else:
            shutil.rmtree(path, ignore_errors)

    def unpack(self, path, extract_dir=None):
        shutil.unpack_archive(path, extract_dir)

    def archive(self, file_name, base_dir, format="zip"):
        # 如果文件名带后缀则去掉
        if file_name.endswith(".zip"):
            file_name = file_name[:-5]
        shutil.make_archive(file_name, root_dir=base_dir, base_dir="./", format=format)

    def search_file(self, path, file_name, recursive=False):
        """模糊查询文件"""
        tmp_dirs = glob.glob(os.path.join(path, "*" + file_name + "*"), recursive=recursive)
        # 会搜出目录来，只返回文件
        return sorted([i for i in tmp_dirs if os.path.isfile(i)])

    def list_dir_file(self, path):
        """列出目录下的文件，按照文件名排序"""
        return sorted([i for i in os.listdir(path) if os.path.isfile(os.path.join(path, i))])

    def list_dir_tree(self, path, file_type="folder"):
        """递归列出目录下的文件，按照文件名排序"""
        # 列出所有目录
        if file_type == "folder":
            file_list = []
            for maindir, subdirs, file_name_list in os.walk(path):
                for subdir in subdirs:
                    path = os.path.join(maindir, subdir)
                    file_list.append(path)

        else:
            file_list = []
            for maindir, subdirs, file_name_list in os.walk(path):
                for filename in file_name_list:
                    file_path = os.path.join(maindir, filename)
                    file_list.append(file_path)
        return sorted(file_list)


FileManger = FileStorage().file_storage


def storage_type():
    """获取当前存储类型"""
    return FileManger.storage_type()


def parse_dir_tree2json(lst):
    """列表返回目录树结构转化为json
    接受格式：
        ["/a/b/c", "/a/d", "a/b/e"]
    返回索引
        {
            "a": {
                "b": {
                    "c": {},
                    "e": {}
                },
                "d": {
                }
            }
        }
    返回element-ui格式
        [{
            "label": "a",
            "children": [
                {
                    "label": "b",
                    "children": [
                        {
                            "label": "c",
                            "children": []
                        },
                        {
                            "label": "e",
                            "children": []
                        }
                    ]
                },
                {
                    "label": "b",
                    "children": []
                },
        }]
    """
    # element-ui 树形json结构
    data = []
    # 构造索引树
    data_index = {}
    # 先按长度倒排序
    new_lst = sorted(lst, key=lambda x: -len(x))
    data = []
    for i in new_lst:
        dirs = i.split("/")
        tmp_index = data_index
        tmp_data = data
        for i in dirs:
            if i == "":
                continue
            # 判断目录是否在索引树来判断是否要生成创建对象
            if i not in tmp_index:
                tmp_index[i] = {}
                child = {"label": i, "children": []}
                tmp_data.append(child)
                tmp_data = child["children"]
            else:
                for j in tmp_data:
                    if j["label"] == i:
                        tmp_data = j["children"]
            tmp_index = tmp_index[i]
    return {"index": data_index, "data": data}


def path_hijack(path):
    """文件路径拦截方法，用于处理nfs或s3文件重命名
    /nfs/dap/data/dap/xxx.py ==> /nfs/dap/data/dap/xxx.py
    xxx.py ==> /nfs/dap/data/dap/xxx.py
    """
    if not path:
        return ""
    try:
        if g.space:
            namespace = g.space.name
        else:
            return path
    except:
        return path
    if storage_type() == "nfs":
        # 已经存在项目组目录前缀的文件不再做处理, path需要去掉打头的"/"
        data = (
            os.path.join(config.DATA_STORAGE_PATH, namespace, path.lstrip("/"))
            if not (
                path.startswith(config.DATA_STORAGE_PATH)
                or path.startswith(config.STATIC_DIR)
                or path.startswith(config.UPLOAD_PATH)
            )
            else path
        )
    else:
        data = path
    return data


def path_release(path, second_dir=""):
    """路径反处理，隐藏路径统一前缀，用于处理nfs或s3文件在平台展示
    /nfs/dap/data/dap/xxx.py ==> xxx.py
    xxx.py ==> xxx.py

    second_dir: 多处理一层目录
    """
    if not path:
        return ""
    try:
        if g.space:
            namespace = g.space.name
        else:
            return path
    except:
        return path
    if storage_type() == "nfs":
        if not path.startswith(config.DATA_STORAGE_PATH):
            return path
        if second_dir:
            return path.replace(os.path.join(config.DATA_STORAGE_PATH, namespace, second_dir.lstrip("/")), "")
        else:
            return path.replace(os.path.join(config.DATA_STORAGE_PATH, namespace), "")
    else:
        return path


@contextmanager
def read(path, mode="r"):
    """读取指定文件"""
    f = FileManger.read_file(path_hijack(path), mode=mode)
    yield f
    f.close()


@contextmanager
def write(path, mode="w"):
    """写取指定文件"""
    f = FileManger.write_file(path_hijack(path), mode=mode)
    yield f
    f.close()


def list_dir_tree(path, file_type="folder"):
    """列出目录下文件or子目录"""
    origin_dirs = FileManger.list_dir_tree(path_hijack(path), file_type)
    # 按照项目组隐藏目录统一前缀
    return [path_release(i, path) for i in origin_dirs]


def list_dir_file(path):
    """列出目录下的所有文件"""
    return FileManger.list_dir_file(path_hijack(path))


def search_file(path, file_name, recursive=False):
    return FileManger.search_file(path_hijack(path), file_name, recursive)


def exists(path):
    """检查文件或目录是否存在"""
    return FileManger.exists(path_hijack(path))


def dirname(path):
    """获取路径的最后一个目录"""
    return FileManger.dirname(path_hijack(path))


def basename(path):
    """获取路径的最后一个文件名"""
    return FileManger.basename(path_hijack(path))


def join(path, *p):
    """连接目录和文件"""
    return FileManger.join(path_hijack(path), *p)


def copy_dir(src, dst):
    """复制目录"""
    return FileManger.copy_dir(path_hijack(src), path_hijack(dst))


def copy(src, dst):
    """复制文件"""
    return FileManger.copy(path_hijack(src), path_hijack(dst))


def move(src, dst):
    """复制文件"""
    return FileManger.move(path_hijack(src), path_hijack(dst))


def move_from_tmp(src, dst):
    """复制文件"""
    return FileManger.move(src, path_hijack(dst))


def delete(path, ignore_errors=False, is_file=False):
    """删除目录"""
    return FileManger.delete(path_hijack(path), ignore_errors=ignore_errors, is_file=is_file)


def unpack(path, extract_dir=None):
    """解压文件
    注意，这种方式解压出来的编码格式是cp347, 所以中文是乱码
    """
    return FileManger.unpack(path_hijack(path), extract_dir=path_hijack(extract_dir))


def archive(filename, path):
    """归档文件
    :filename: 压缩文件全路径
    :path: 打包目录
    :root_dir: 打包文件根目录
    """
    return FileManger.archive(path_hijack(filename), path_hijack(path))


def makedirs(path, ignore_errors=False):
    """创建目录"""
    return FileManger.makedirs(path_hijack(path), ignore_errors=ignore_errors)


def isdir(path):
    """创建目录"""
    return FileManger.isdir(path_hijack(path))


def scandir(path):
    return FileManger.scandir(path_hijack(path))


if __name__ == "__main__":
    # assert storage_type() == "nfs"
    # delete("./storage_test", ignore_errors=True)
    # delete("./storage_test2", ignore_errors=True)
    # makedirs("./storage_test")
    # print(exists("./storage_test"))
    # with write(join("./storage_test", "test.txt")) as f:
    #     f.write("abcd1234")
    # assert basename(join("./storage_test", "test.txt")) == "test.txt"
    # assert dirname(join("./storage_test", "test.txt")) == "./storage_test"
    # with read(join("./storage_test", "test.txt")) as f:
    #     assert f.read() == "abcd1234"
    # copy(join("./storage_test", "test.txt"), join("./storage_test", "test2.txt"))
    # print(exists(join("./storage_test", "test2.txt")))
    # copy_dir("./storage_test", "./storage_test2")

    # zip文件
    archive(
        "/Users/a/Desktop/gitlab/dap_server/app/utils/storage_test/test.zip",
        path="/Users/a/Desktop/gitlab/dap_server/app/utils/storage_test2",
    )
    # delete("./storage_test")
    # delete("./storage_test2")
