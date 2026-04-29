/*
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-05-07 23:09:19
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-06-13 18:36:05
 */
import { get } from 'vuex-pathify';
import tools from '@/tools';
// api
import FileManagerService from '@/services/file-manage.service';
import StorageService from '@/services/storage.service';

export default {
  name: 'FileManage',

  data() {
    return {
      tensorboardUrl: '',
    };
  },

  mounted() {
    this.initFrame();
  },

  computed: {
    ...get('space/*')
  },

  methods: {
    // 初始化iframe
    initFrame() {
      FileManagerService.getFileUrl(this.space.id).then((res) => {
        const role = StorageService.getFilesystemPermission();

        const tensUrl = res.file_manager_url;
        // 获取时间戳
        const time = new Date().getTime();
        // 判断当前url是否完整
        if (window.location.hostname === 'localhost') {
          this.tensorboardUrl = `http://10.70.12.11:8081${tensUrl}?v=${time}&role=${role}`;
        } else {
          const localNetPath = tools.utils.getLocalNetPath();
          const origin = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin; // eslint-disable-line
          this.tensorboardUrl = `${origin}${tensUrl}?v=${time}&role=${role}`;
        }
      });
      const frame = this.$refs.fileManager;
      frame.setAttribute('sandbox', 'allow-same-origin allow-scripts allow-popups allow-forms allow-downloads');
      frame.setAttribute('seamless', true);
      frame.setAttribute('frameBorder', 0);
    },
  },
};
