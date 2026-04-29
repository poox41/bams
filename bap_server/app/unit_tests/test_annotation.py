from app.annotation.models import AnnotationTaskModel, AnnotationPictureModel
from app.annotation.service import delete_manual_annotation
from app.storage.database import sqlalchemy_session
from app.unit_tests.common import BaseTestCase


class FlaskTestCase(BaseTestCase):
    def setUp(self):
        self.create_test_app()
        self.picture_index = "1"
        with sqlalchemy_session() as session:
            annotation_tasks = session.query(AnnotationTaskModel).filter(AnnotationTaskModel.deleted.is_(False)).all()
            for annotation_task in annotation_tasks:
                annotation_task.delete()
                session.add(annotation_task)
                # 删除所有的图片
                pictrues = (
                    session.query(AnnotationPictureModel)
                    .filter(AnnotationPictureModel.annotation_task_id == annotation_task.id)
                    .all()
                )
                for picture in pictrues:
                    picture.delete()
                    session.add(picture)
                session.flush()

    def test_create_algorithm(self):
        # 添加标注任务
        status, test_annotation = self.post(
            "/v1/spaces/{space_id}/annotation_task/manual".format(space_id=self.test_space_id),
            {
                "destination_path": "/nfs/dap/data/destination_path/fff",
                "name": "tes38",
                "source_path": "/nfs/dap/data/source_pic/sfz/",
            },
        )
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(test_annotation, "name", "tes38")

        # 删除的任务id
        delete_id_1 = test_annotation["id"]

        status, test_annotation = self.post(
            "/v1/spaces/{space_id}/annotation_task/manual".format(space_id=self.test_space_id),
            {
                "destination_path": "/nfs/dap/data/destination_path/slf",
                "name": "tes39",
                "source_path": "/nfs/dap/data/source_pic/sfz",
            },
        )
        self.assertEqual(status, 201)
        self.assertxDictContainsEqual(test_annotation, "name", "tes39")
        delete_id_2 = test_annotation["id"]

        # 查询单个
        status, test_delete_algorithm_version = self.get(
            "/v1/spaces/{space_id}/annotation_task/manual/{annotation_task_id}".format(
                space_id=self.test_space_id, annotation_task_id=delete_id_1
            )
        )
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_annotation, "name", "tes39")

        # 列表
        status, test_annotation_list = self.get(
            "/v1/spaces/{space_id}/annotation_task/manual".format(
                space_id=self.test_space_id,
            )
        )
        self.assertEqual(status, 200)
        self.assertEqual(len(test_annotation_list), 2)

        # 修改
        status, test_annotation = self.patch(
            "/v1/spaces/{space_id}/annotation_task/manual/{annotation_task_id}".format(
                space_id=self.test_space_id, annotation_task_id=test_annotation["id"]
            ),
            {
                "name": "test390",
            },
        )
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_annotation, "name", "test390")

        # 获取单个图片url
        status, test_picture = self.get(
            "/v1/spaces/{space_id}/annotation_task/manual/{annotation_task_id}/{picture_index}".format(
                space_id=self.test_space_id, annotation_task_id=test_annotation["id"], picture_index=self.picture_index
            )
        )
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_picture, "index", self.picture_index)
        self.assertxDictContainsEqual(test_picture, "annotation_task_id", test_annotation["id"])

        # 收藏单个图片
        status, test_picture = self.patch(
            "/v1/spaces/{space_id}/annotation_task/manual/{annotation_task_id}/{picture_index}".format(
                space_id=self.test_space_id, annotation_task_id=test_annotation["id"], picture_index=self.picture_index
            ),
            {"collected": "True"},
        )
        self.assertEqual(status, 200)
        self.assertxDictContainsEqual(test_picture, "collected", "True")

        # 保存标注信息
        status, test_annotation = self.post(
            "/v1/spaces/{space_id}/annotation_task/manual/{annotation_task_id}".format(
                space_id=self.test_space_id, annotation_task_id=test_annotation["id"]
            ),
            {
                "image_height": "113",
                "image_path": test_picture["path"],
                "image_width": "151",
                "index": self.picture_index,
                "line_color": [255, 0, 0, 128],
                "shapes": [{"label": "ss", "points": [[7, 25], [34, 24], [34, 59], [5, 57]], "shape_type": "polygon"}],
            },
        )
        self.assertEqual(status, 200)

        # 删除
        status, test_delete_algorithm_version = self.delete(
            "/v1/spaces/{space_id}/annotation_task/manual/{annotation_task_id}".format(
                space_id=self.test_space_id, annotation_task_id=delete_id_1
            )
        )
        self.assertEqual(status, 200)

        status, test_delete_algorithm_version = self.delete(
            "/v1/spaces/{space_id}/annotation_task/manual/{annotation_task_id}".format(
                space_id=self.test_space_id, annotation_task_id=delete_id_2
            )
        )
        self.assertEqual(status, 200)
