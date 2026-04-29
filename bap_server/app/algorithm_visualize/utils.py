# !/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@CreateTime: 2022/2/23 下午16:55
@Author: chong.yuan
@Contact: chong.yuan@daocloud.io
@IDE: PyCharm
"""
from app.storage.database import sqlalchemy_session

from app.algorithm_visualize.models import (
    Canvas,
    CanvasStatusEnum,
)


def delete_canvas(canvas_id="", algorithm_id="", space_id="", from_train=False):
    """
    删除当前画布关联的训练/算法项目时, 同步删除当前画布
    """
    with sqlalchemy_session() as session:
        if algorithm_id:
            canvas = (
                session.query(Canvas)
                .filter(Canvas.algorithm_id == algorithm_id, Canvas.status == CanvasStatusEnum.Waiting)
                .order_by(Canvas.created_at.desc())
                .first()
            )
        elif canvas_id:
            canvas = session.query(Canvas).filter(Canvas.id == canvas_id).first()
        # 如果没有匹配的画布, 不进行删除操作, ps: 已经归档的画布不在这里进行删除
        if not canvas:
            return

        # 从训练任务列表删除时, 如果当前画布是最新画布, 不进行删除
        if from_train:
            canvas_new = (
                session.query(Canvas)
                .filter(Canvas.algorithm_id == algorithm_id, Canvas.space_id == space_id)
                .order_by(Canvas.created_at.desc())
                .first()
            )
            if canvas_new and canvas_new.id == canvas_id:
                return
        canvas.delete()
        session.add(canvas)
