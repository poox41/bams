#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
@version: 1.0.0
@author: zheng guang
@contact: zg.zhu@daocloud.io
@time: 18/4/13 下午12:15
"""
from uuid import uuid4

from werkzeug.security import generate_password_hash

from app.ai_frameworks.service import init_ai_frameworks_default
from app.common.service import init_gpu_type_default
from app.organization.models import Organization, OrganizationUserRelationship
from app.schedule.schedule import init_priority_default
from app.category.service import init_category
from app.algorithm_visualize.service import init_component
from app.storage.database import sqlalchemy_session
from app.template.service import init_template
from app.user.models import User
from app.zone.models import Area, AvailableZone, Env
from app.config.common import config
from app.space.models import Space
from app.organization.models import OrganizationUserRelationship, USER_ORGANIZATION_ROLE_MEMBER
import logging
from app.config.common import config

LOG = logging.getLogger(__name__)

dataset_file_path = config.UNSTRUCTURED_DATA_PATH + "/demo_dataset"
tf_dataset_file_path = config.UNSTRUCTURED_DATA_PATH + "/MNIST"
torch_dataset_file_path = config.UNSTRUCTURED_DATA_PATH + "/torch_dataset"


def setup_default_data():
    init_platform_default()
    init_ai_frameworks_default()
    init_priority_default()
    init_gpu_type_default()
    init_template()
    init_category()
    init_component()
    update_organization_user()


def init_platform_default():
    with sqlalchemy_session() as session:
        user = session.query(User).filter().first()
        if not user:
            password_hash = generate_password_hash("admin")
            user = User(
                id=str(uuid4()),
                email="support@daocloud.io",
                username="admin",
                password=password_hash,
                platform_role="platform_admin",
                phone_number="18900000000",
                company_name="",
            )
            session.add(user)
            LOG.info("Default platform admin user created.")

        organization = session.query(Organization).filter().first()
        if not organization:
            organization = Organization(
                name="defaultorganization",
                short_name="默认组织",
            )
            session.add(organization)
            session.flush()
            LOG.info("Default platform organization created.")

            organization_user = OrganizationUserRelationship(
                organization_id=organization.id, user_id=user.id, role="organization_admin"
            )
            session.add(organization_user)
            LOG.info("Added default admin user to default organization.")

        # 不再初始化dap
        # space = session.query(SpaceBasic).filter().first()
        # # space_id = str(uuid4())
        # if not space:
        #     space = create_space(
        #         space_name="dap",
        #         short_name="dap",
        #         organization_id=organization.id,
        #         description="default space",
        #         cpu=100,
        #         memory=100,
        #         gpu=100,
        #         task_count=10
        #      )
        #     LOG.info("Default platform space created.")

        # 平台管理员在租户视图默认为租户管理员角色，不再加入租户成员中
        # space_user = SpaceUserRelationship(space_id=space.id, user_id=user.id, role="space_admin")
        # session.add(space_user)
        # LOG.info("Added default admin user to default space.")

        # 不再初始化
        # dataset = session.query(DataSetModel).filter(DataSetModel.name == "tensorflow-demo").first()
        # if not dataset:
        #     dataset = DataSetModel(
        #         name="tensorflow-demo",
        #         description="tensorflow demo dataset",
        #         data_type="unstructured",
        #         import_method="service",
        #         file_path=dataset_file_path,
        #         owner_name=user.username,
        #         owner_id=user.id,
        #         space_id=space.id,
        #         is_preset=True
        #     )
        #     session.add(dataset)
        #     LOG.info("dataset {}  created ! ".format(dataset.name))

        # torch_dataset = session.query(DataSetModel).filter(DataSetModel.name == "pytorch-demo").first()
        # if not torch_dataset:
        #     torch_dataset = DataSetModel(
        #         name="pytorch-demo",
        #         description="pytorch demo dataset",
        #         data_type="unstructured",
        #         import_method="service",
        #         file_path=torch_dataset_file_path,
        #         owner_name=user.username,
        #         owner_id=user.id,
        #         space_id=space.id,
        #         is_preset=True
        #     )
        #     session.add(torch_dataset)
        #     LOG.info("dataset {}  created ! ".format(torch_dataset.name))

        zone = session.query(AvailableZone).filter().all()
        env = session.query(Env).filter().all()
        area = session.query(Area).filter().all()

        if not zone and not env and not area:
            env_id = str(uuid4())
            env = Env(id=env_id, name="DEV")
            session.add(env)
            area_id = str(uuid4())
            area = Area(id=area_id, name="Default")
            session.add(area)
            zone_id = str(uuid4())
            zone = AvailableZone(id=zone_id, name="Default-DEV", area_id=area_id, env_id=env_id, available=True)
            session.add(zone)
            LOG.info("Default Zone Created.")


def update_organization_user():
    '''
    更新租户改造后的租户数据和原数据兼容问题
    '''
    if config.UPDATE_ORGANIZATION_USERS:
        with sqlalchemy_session() as session:
            # 查出原所有"租户"下所有用户
            spaces = session.query(Space).all()

            # 将用户更新到对应租户下
            organization_users = []
            for space in spaces:
                for user in space.users:
                    organization_user = (
                        session.query(OrganizationUserRelationship)
                            .filter(OrganizationUserRelationship.user_id == user.id)
                            .filter(OrganizationUserRelationship.organization_id == space.organization_id)
                            .first()
                    )
                    # 避免重复添加
                    if not organization_user:
                        o_user = OrganizationUserRelationship(
                            organization_id=space.organization_id,
                            user_id=user.id,
                            role= USER_ORGANIZATION_ROLE_MEMBER
                        )
                        organization_users.append(o_user)
            session.add_all(organization_users)
            LOG.info("old organization users have been synced")
