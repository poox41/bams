import Vue from 'vue';
import Router from 'vue-router';
// 引入页面
import Login from '../view/pages/login/index.vue';
import FileManage from '../view/pages/file-manage/index.vue';
import TagList from '../view/pages/tag/tag-list/index.vue';
import TagListDetail from '../view/pages/tag/tag-list-detail/index.vue';
import DatasetList from '../view/pages/dataset/dataset-list/index.vue';
import AllDatasetList from '../view/pages/dataset/all-dataset-list/index.vue';
import DatasetDetail from '../view/pages/dataset/dataset-detail/index.vue';
import ProjectDetail from '../view/pages/project-detail/index.vue';
import ProjectList from '../view/pages/project-list/index.vue';
import Homepage from '../view/pages/homepage/index.vue';
import TenantContainer from '../view/pages/tenant/container/container.vue';
import NodeOverview from '../view/pages/node-overview/index.vue';
import GpuOverview from '../view/pages/gpu-overview/index.vue';
import Personage from '../view/pages/personage/index.vue';
import UserManage from '../view/pages/user-manage/index.vue';
import SpaceManage from '../view/pages/space-manage/index.vue';
import RoleManage from '../view/pages/role-manage/index.vue';
import VersionInfo from '../view/pages/version-info/index.vue';
import AlgorithmList from '../view/pages/algorithm-list/index.vue';
import AlgorithmDetail from '../view/pages/algorithm-detail/index.vue';
import AlgorithmEditor from '../view/pages/algorithm-editor/index.vue';
import CostManage from '../view/pages/costmanage/index.vue';
import TrainDetail from '../view/pages/train-detail/index.vue';
import ManualAnnotationList from '../view/pages/manual-annotation-list/index.vue';
import ManualAnnotationDetailList from '../view/pages/manual-annotation/list/index.vue';
import ManualAnnotation from '../view/pages/manual-annotation/detail/index.vue';
import ServingList from '../view/pages/serving-list/index.vue';
import ServingDetail from '../view/pages/serving-detail/index.vue';
import Welcome from '../view/pages/welcome/index.vue';

import MirrorList from '../view/pages/mirror-list/index.vue';
import MirrorDetail from '../view/pages/mirror-detail/index.vue';
// 模型压缩
import ModelCompression from '../view/pages/model-compression/index.vue';
// 模型
import ModelCompressionDetail from '../view/pages/model-compression/taskDetail/index.vue';
import CompressVersionDetail from '../view/pages/model-compression/compressVersionDetail/index.vue';
// 执行压缩任务
import CreateCompressionTask from '../view/pages/model-compression/taskDetail/createCompressionTask.vue';

import DataWorkSpaceList from '../view/pages/data-work-space/space-list/index.vue';
import TeamAnnotationTaskList from '../view/pages/team-annotation-task/task-list/index.vue';
import TeamTaksDetail from '../view/pages/team-annotation-task/task-detail/index.vue';

// 工作区
import WorkSpaceDetail from '../view/pages/data-work-space/work-space-detail/index.vue';
// 资源规格管理
import ResourceManagement from '../view/pages/resource-management/index.vue';

import MembersManagement from '../view/pages/members-management/index.vue';
// 模型仓库
import ModelRepoList from '../view/pages/model-repository/index.vue';
// 版本列表
import VersionList from '../view/pages/model-repository/version-list/index.vue';
// 版本详情
import VersionDetail from '../view/pages/model-repository/version-detail/index.vue';
// 创建版本
import CreateVersion from '../view/pages/model-repository/create-version/index.vue';
import SpaceManageDetail from '../view/pages/space-manage-detail/index.vue';
import SpaceProjectTeam from '../view/pages/space-project-team/index.vue';

// 审计日志
import AuditLog from '../view/pages/audit-log/index.vue';
// 租户监控
import TenantMonitor from '../view/pages/tenant-monitor/index.vue';
// 资源任务管理
import ResourceTaskManagement from '../view/pages/resource-task-management/index.vue';
// 可视化组件管理
import ComponentManage from '../view/pages/component-manage/index.vue';
// 开发者文档
import Document from '../view/pages/document/index.vue';
import TemplateManage from '../view/pages/template-manage/index.vue';

Vue.use(Router);

export const constantRoutes = [
  // {
  //   path: '/',
  //   name: 'home',
  //   redirect: {
  //     name: 'Login',
  //   },
  // },
  {
    path: '/login',
    name: 'Login',
    component: Login,
  },
  {
    path: '/tenant',
    name: 'tenant',
    component: TenantContainer,
    children: [
      {
        path: '/document',
        name: 'Document',
        component: Document,
      },
      {
        path: '/homepage',
        name: 'Homepage',
        component: Homepage,
        meta: {
          type: 'Homepage',
          label: '集群概览'
        },
      },
      {
        path: '/node-overview',
        name: 'NodeOverview',
        component: NodeOverview,
        meta: {
          type: 'NodeOverview',
          label: '节点监控'
        },
      },
      {
        path: '/gpu-overview',
        name: 'GpuOverview',
        component: GpuOverview,
        meta: {
          type: 'GpuOverview',
          label: 'GPU监控'
        },
      },
      {
        path: '/personage',
        name: 'Personage',
        component: Personage,
        meta: {
          type: 'Personage',
          label: '个人信息'
        },
      },
      {
        path: '/mirror-list',
        name: 'MirrorList',
        component: MirrorList,
        meta: {
          type: 'MirrorList',
          label: '模型镜像'
        },
      },
      {
        path: '/mirror-detail/:id',
        name: 'MirrorDetail',
        component: MirrorDetail,
        meta: {
          type: 'MirrorList',
          label: '详情'
        },
      },
      {
        path: '/spacemanage',
        name: 'SpaceManage',
        component: SpaceManage,
        meta: {
          type: 'SpaceManage',
          label: '租户管理'
        },
      },
      {
        path: '/usermanage',
        name: 'UserManage',
        component: UserManage,
        meta: {
          type: 'UserManage',
          label: '用户管理'
        },
      },
      {
        path: '/versioninfo',
        name: 'VersionInfo',
        component: VersionInfo,
        meta: {
          type: 'VersionInfo',
          label: '版本信息'
        },
      },
      {
        path: '/costmanage',
        name: 'CostManage',
        component: CostManage,
        meta: {
          type: 'CostManage',
          label: '计费统计'
        },
      },
      {
        path: '/project-list',
        name: 'ProjectList',
        component: ProjectList,
        meta: {
          type: 'ProjectList',
          label: '训练项目'
        },
      },
      {
        path: '/serving-list',
        name: 'ServingList',
        component: ServingList,
        meta: {
          type: 'ServingList',
          label: '服务列表'
        },
      },
      {
        path: '/serving-detail/:id',
        name: 'ServingDetail',
        component: ServingDetail,
        meta: {
          type: 'ServingList',
          label: '详情'
        },
      },
      {
        path: '/file-manage',
        name: 'FileManage',
        component: FileManage,
        meta: {
          type: 'FileManage',
          label: '文件管理'
        },
      },
      {
        path: '/tag-list',
        name: 'TagList',
        component: TagList,
        meta: {
          type: 'TagList',
          label: '标签组'
        }
      },
      {
        path: '/tag-list-detail/:id/:name',
        name: 'TagListDetail',
        component: TagListDetail,
        meta: {
          type: 'TagList',
          label: '标签组详情'
        }
      },
      // {
      //   path: '/tag-list-detail2/:id',
      //   name: 'TagListDetail2',
      //   component: TagListDetail2,
      //   meta: {
      //     type: 'TagLisDetail',
      //     label: '标签组详情'
      //   }
      // },
      {
        path: '/dataset-list',
        name: 'DatasetList',
        component: DatasetList,
        meta: {
          type: 'DatasetList',
          label: '数据集'
        },
      },
      {
        path: '/all-dataset-list/:breadLabel',
        name: 'AllDatasetList',
        component: AllDatasetList,
        meta: {
          type: 'DatasetList',
          label: '数据集'
        },
      },
      {
        path: '/dataset-detail/:id/:last',
        name: 'DatasetDetail',
        component: DatasetDetail,
        meta: {
          type: 'DatasetList',
          label: '版本详情'
        },
      },
      {
        path: '/work-sapce-list',
        name: 'DataWorkSpaceList',
        component: DataWorkSpaceList,
        meta: {
          type: 'DataWorkSpaceList',
          label: '数据工作区'
        },
      },
      {
        path: '/work-sapce-detail/:id',
        name: 'WorkSpaceDetail',
        component: WorkSpaceDetail,
        meta: {
          type: 'DataWorkSpaceList',
          label: '数据工作区详情'
        },
      },
      {
        path: '/team-task-list',
        name: 'TeamAnnotationTaskList',
        component: TeamAnnotationTaskList,
        meta: {
          type: 'TeamAnnotationTaskList',
          label: '协作标注任务'
        },
      },
      {
        path: '/team-task-detail/:id/:annotationId',
        name: 'TeamTaksDetail',
        component: TeamTaksDetail,
        meta: {
          type: 'TeamAnnotationTaskList',
          label: '协作标注任务详情'
        },
      },
      {
        path: '/algorithm-list',
        name: 'AlgorithmList',
        component: AlgorithmList,
        meta: {
          type: 'AlgorithmList',
          label: '算法列表'
        },
      },
      {
        path: '/algorithm-detail/:id/:type',
        name: 'AlgorithmDetail',
        component: AlgorithmDetail,
        meta: {
          type: 'AlgorithmList',
          label: '详情'
        },
      },
      {
        path: '/algorithm-editor/:algorId/:breadLabel',
        name: 'AlgorithmEditor',
        component: AlgorithmEditor,
        meta: {
          type: 'AlgorithmList',
          label: '文件编辑'
        },
      },
      {
        path: '/project-detail/:id',
        name: 'ProjectDetail',
        component: ProjectDetail,
        meta: {
          type: 'ProjectList',
          label: '训练详情'
        },
      },
      {
        path: '/train-detail/:id',
        name: 'TrainDetail',
        component: TrainDetail,
        meta: {
          type: 'ProjectList',
          label: '训练详情'
        },
      },
      {
        path: '/manual-annotation-list',
        name: 'ManualAnnotationList',
        component: ManualAnnotationList,
        meta: {
          type: 'ManualAnnotationList',
          label: '数据标注'
        },
      },
      {
        path: '/manual-annotation/detail-list/:id',
        name: 'ManualAnnotationDetailList',
        component: ManualAnnotationDetailList,
        meta: {
          type: 'ManualAnnotationList',
          label: '详情'
        },
      },
      {
        path: '/manual-annotation/detail/:id/:picIndex',
        name: 'ManualAnnotationDetail',
        component: ManualAnnotation,
        meta: {
          type: 'ManualAnnotationList',
          label: '标注'
        },
      },
      {
        path: '/model-compression',
        name: 'ModelCompression',
        component: ModelCompression,
        meta: {
          type: 'ModelCompression',
          label: '模型压缩'
        },
      },
      // {
      //   path: '/image-list',
      //   name: 'ImageList',
      //   component: ImageList,
      //   meta: {
      //     type: 'ImageList',
      //     label: '图像增强'
      //   },
      // },
      // {
      //   path: '/image/:id',
      //   name: 'Image',
      //   component: Image,
      //   meta: {
      //     type: 'ImageList',
      //     label: '详情'
      //   },
      // },
      {
        path: '/model-compression/taskDetail/:id/:breadLabel',
        name: 'ModelCompressionDetail',
        component: ModelCompressionDetail,
        meta: {
          type: 'ModelCompression',
          label: '详情'
        },
      },
      {
        path: '/model-compressionn/create-compression-task/:id',
        name: 'CreateCompressionTask',
        component: CreateCompressionTask,
        meta: {
          type: 'ModelCompression',
          label: '执行压缩任务'
        }
      },
      {
        path:
          '/model-compression/compressVersionDetail/:id/:version/:compressType',
        name: 'CompressVersionDetail',
        component: CompressVersionDetail,
        meta: {
          type: 'ModelCompression',
          label: '版本详情'
        },
      },
      {
        path: '/resource-management',
        name: 'ResourceManagement',
        component: ResourceManagement,
        meta: {
          type: 'ResourceManagement',
          label: '租户管理'
        },
      },
      {
        path: '/members-management',
        name: 'MembersManagement',
        component: MembersManagement,
        meta: {
          type: 'MembersManagement',
          label: '成员管理'
        },
      },
      {
        path: '/rolemanage',
        name: 'RoleManage',
        component: RoleManage,
        meta: {
          type: 'RoleManage',
          label: '角色管理'
        },
      },
      {
        path: '/model-repository',
        name: 'ModelRepoList',
        component: ModelRepoList,
        meta: {
          type: 'ModelRepoList',
          label: '模型列表'
        },
      },
      {
        path: '/version-list/:id/:breadLabel',
        name: 'VersionList',
        component: VersionList,
        meta: {
          type: 'ModelRepoList',
          label: '版本列表'
        },
      },
      {
        path: '/version-detail/:repoId/:versionId',
        name: 'VersionDetail',
        component: VersionDetail,
        meta: {
          type: 'VersionList',
          label: '版本详情'
        }
      },
      {
        path: '/create-version/:id',
        name: 'CreateVersion',
        component: CreateVersion,
        meta: {
          type: 'VersionList',
          label: '新增版本'
        }
      },
      {
        path: '/welcome',
        name: 'Welcome',
        component: Welcome,
        meta: {
          type: 'Welcome',
          label: '首页'
        },
      },
      {
        path: '/spaceManageDetail/:id',
        name: 'SpaceManageDetail',
        component: SpaceManageDetail,
        meta: {
          type: 'SpaceManage',
          label: '租户详情'
        },
      },
      {
        path: '/spaceProjectTeam/:tenantId/:spaceId',
        name: 'SpaceProjectTeam',
        component: SpaceProjectTeam,
        meta: {
          type: 'SpaceManage',
          label: '项目组详情'
        },
      },
      {
        path: '/audit-log',
        name: 'AuditLog',
        component: AuditLog,
        meta: {
          type: 'AuditLog',
          label: '审计日志'
        },
      },
      {
        path: '/tenant-monitor',
        name: 'TenantMonitor',
        component: TenantMonitor,
        meta: {
          type: 'TenantMonitor',
          label: '租户监控'
        },
      },
      {
        path: '/resource-task-management',
        name: 'ResourceTaskManagement',
        component: ResourceTaskManagement,
        meta: {
          type: 'ResourceTaskManagement',
          label: '资源任务管理'
        },
      },
      {
        path: '/componentManage',
        name: 'ComponentManage',
        component: ComponentManage,
        meta: {
          type: 'ComponentManage',
          label: '可视化组件管理'
        },
      },
      {
        path: '/templateManage',
        name: 'TemplateManage',
        component: TemplateManage,
        meta: {
          type: 'TemplateManage',
          label: '算法模板管理'
        },
      },
      {
        path: '/license-info/:id?',
        name: 'LicenseInfo',
        component: () => import('../view/pages/license-info/index.vue'),
        meta: {
          type: 'LicenseInfo',
          label: 'License信息'
        }
      },
      {
        path: '/license/activate',
        name: 'LicenseActivate',
        component: () => import('@/view/pages/license-info/activate.vue'),
        meta: {
          label: 'License 激活'
        }
      },
    ],
  },
];
const createRouter = name => new Router({
  base: window.__POWERED_BY_QIANKUN__ ? `/${name}` : '/', // eslint-disable-line
  scrollBehavior: () => ({ y: 0 }),
  mode: 'history',
  routes: constantRoutes
});

// const VueRouterPush = Router.prototype.push;
// Router.prototype.push = function push(to) {
//   return VueRouterPush.call(this, to).catch(err => err);
// };
const router = createRouter;

// Detail see: https://github.com/vuejs/vue-router/issues/1234#issuecomment-357941465
export function resetRouter() {
  const newRouter = createRouter();
  router.matcher = newRouter.matcher;
}
export default router;
