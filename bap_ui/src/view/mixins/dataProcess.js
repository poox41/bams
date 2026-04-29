const DataSet = require('@antv/data-set');

export default {
  methods: {
    // 当小时和分钟小于10时，在前面加个‘0’, 并返回05:05这种时间格式
    filterHourAndMin(hours, minutes) {
      let hour = '';
      let minute = '';
      if (hours < 10) {
        hour = `0${hours}`;
      } else {
        hour = hours;
      }
      if (minutes < 10) {
        minute = `0${minutes}`;
      } else {
        minute = minutes;
      }

      return `${hour}:${minute}`;
    },

    filterHourMinAndSecond(hours, minutes, seconds) {
      let hour = '';
      let minute = '';
      let second = '';
      if (hours < 10) {
        hour = `0${hours}`;
      } else {
        hour = hours;
      }
      if (minutes < 10) {
        minute = `0${minutes}`;
      } else {
        minute = minutes;
      }
      if (seconds < 10) {
        second = `0${seconds}`;
      } else {
        second = seconds;
      }

      return `${hour}:${minute}:${second}`;
    },
    // 合并数据
    reformData_doubleY(dataA, dataB, dataC) {
      const arr = [];
      dataA.forEach((element, index) => {
        element.poddata = dataB[index].values;  // eslint-disable-line
        element.podmemory = dataC[index].values; // eslint-disable-line
        arr.push(element);
      });
      if (arr.length > 0) {
       return this.even_doubleY(arr);
      }
      return [];
    },
    // 清洗双Y轴数据
    even_doubleY(data) {
      const newData = [];
      data.forEach((element, eq) => {
        element.values.forEach((item, index) => {
          const time = new Date(item[0] * 1000);
          const aaa = this.filterHourAndMin(time.getHours(), time.getMinutes());
          const bbb = Math.round(item[1]);
          let ccc = 0;
          let ddd = 0;
          if (element.poddata[index]) {
            ccc = Number(element.poddata[index][1]);
          }
          if (element.podmemory[index]) {
            ddd = Number(element.podmemory[index][1]);
          }
          if (!newData[eq]) {
            newData[eq] = {};
            newData[eq].timeArr = [];
            newData[eq].oneArr = [];
            newData[eq].twoArr = [];
            newData[eq].threeArr = [];
          }
          newData[eq].timeArr.push(aaa);
          newData[eq].oneArr.push(bbb);
          newData[eq].twoArr.push(ccc);
          newData[eq].threeArr.push(ddd);
        });
      });
      return newData;
    },
    // 清洗普罗米修斯接口返回过来的数据，让该数据符合antV图表(single line)所需数据的格式
    // 清洗单条线的折线图
    reformData_line(oldData) {
      const newData = [];
      oldData.forEach((element) => {
        const time = new Date(element[0] * 1000);
        const aaa = this.filterHourAndMin(time.getHours(), time.getMinutes());
        const bbb = Math.round(element[1]);
        newData.push({ key: aaa, value: bbb });
      });
      return newData;
    },

    // 清洗两条线的折线图
    reformData_twoLine(data1, data2, key1, key2) {
      const newData = [];
      data1.forEach((item, index) => {
        const time = new Date(item[0] * 1000);
        const axisX = this.filterHourAndMin(time.getHours(), time.getMinutes());
        const label1 = Math.round(Math.round(item[1]) / 1000000 * 100) / 100; // 保留两位小数
        // console.log(data1.length, data2.length);
        let label2 = '0';
        if (data2[index]) {
          label2 = Math.round(Math.round(data2[index][1]) / 1000000 * 100) / 100; // 保留两位小数
        }
        const arr = { key: axisX };
        arr[key1] = label1;
        arr[key2] = label2;
        newData.push(arr);
      });
      const sourceData = newData;
      const fields = [key1, key2];

      const dv = new DataSet.View().source(sourceData);
      dv.transform({
        type: 'fold',
        fields,
        key: 'label',
        value: 'value',
      });

      return dv.rows;
    },

    // 清洗三条线的折线图
    reformData_threeLine(data1, data2, data3, key1, key2, key3) {
      const newData = [];
      data1.forEach((item, index) => {
        const time = new Date(item[0] * 1000);
        const axisX = this.filterHourAndMin(time.getHours(), time.getMinutes());
        // 1GiB = 1,073,741,824 B
        const label1 = Math.round(Math.round(item[1]) / 1073741824 * 100) / 100; // 保留两位小数
        const label2 = Math.round(data2[index][1] / 1073741824 * 100) / 100; // 保留两位小数
        const label3 = Math.round(data3[index][1] / 1073741824 * 100) / 100; // 保留两位小数
        const arr = { key: axisX };
        arr[key1] = label1;
        arr[key2] = label2;
        arr[key3] = label3;
        newData.push(arr);
      });
      const sourceData = newData;
      const fields = [key1, key2, key3];

      const dv = new DataSet.View().source(sourceData);
      dv.transform({
        type: 'fold',
        fields,
        key: 'label',
        value: 'value',
      });

      return dv.rows;
    },

    // 清洗普罗米修斯接口返回过来的数据，让该数据符合antV图表(single line)所需数据的格式
    // 以下方法用于训练监控（因为需要数据展示需要精确到秒）
    reformData_line_second(oldData) {
      const newData = [];
      oldData.forEach((element) => {
        const time = new Date(element[0] * 1000);
        const aaa = this.filterHourMinAndSecond(time.getHours(), time.getMinutes(), time.getSeconds());
        const bbb = Math.round(element[1]);
        newData.push({ key: aaa, value: bbb });
      });
      return newData;
    },

    // 清洗两条线的折线图
    reformData_twoLine_second(data1, data2, key1, key2) {
      const newData = [];
      data1.forEach((item, index) => {
        const time = new Date(item[0] * 1000);
        const axisX = this.filterHourMinAndSecond(time.getHours(), time.getMinutes(), time.getSeconds());
        const label1 = Math.round(Math.round(item[1]) / 1000000 * 1000) / 1000; // 保留三位小数
        let label2 = '0';
        if (data2[index]) {
          label2 = Math.round(Math.round(data2[index][1]) / 1000000 * 1000) / 1000; // 保留三位小数
        }

        const arr = { key: axisX };
        arr[key1] = label1;
        arr[key2] = label2;
        newData.push(arr);
      });
      const sourceData = newData;
      const fields = [key1, key2];
      const dv = new DataSet.View().source(sourceData);
      dv.transform({
        type: 'fold',
        fields,
        key: 'label',
        value: 'value',
      });

      return dv.rows;
    },

    // 清洗GPU内存使用率和GPU使用率的折线图（两条线）
    reformData_gpu_twoLine_second(data1, data2, key1, key2) {
      const newData = [];
      data1.forEach((item, index) => {
        let axisX = '';
        if (String(item[0]).indexOf(':') < 0) {
          const time = new Date(item[0] * 1000);
          axisX = this.filterHourMinAndSecond(time.getHours(), time.getMinutes(), time.getSeconds());
        } else {
          axisX = String(item[0]);
        }

        const label1 = Math.round(item[1]);
        let label2 = '0';
        if (data2[index]) {
          label2 = Math.round(data2[index][1]);
        }
        const arr = { key: axisX };
        arr[key1] = label1;
        arr[key2] = label2;
        newData.push(arr);
      });
      const sourceData = newData;
      const fields = [key1, key2];

      const dv = new DataSet.View().source(sourceData);
      dv.transform({
        type: 'fold',
        fields,
        key: 'label',
        value: 'value',
      });

      return dv.rows;
    },

    // 清洗三条线的折线图
    reformData_threeLine_second(data1, data2, data3, key1, key2, key3) {
      const newData = [];
      data1.forEach((item, index) => {
        const time = new Date(item[0] * 1000);
        const axisX = this.filterHourMinAndSecond(time.getHours(), time.getMinutes(), time.getSeconds());
        // 1GiB = 1,073,741,824 B
        const label1 = Math.round(Math.round(item[1]) / 1073741824 * 100) / 100; // 保留两位小数
        const label2 = Math.round(data2[index][1] / 1073741824 * 100) / 100; // 保留两位小数
        const label3 = Math.round(data3[index][1] / 1073741824 * 100) / 100; // 保留两位小数
        const arr = { key: axisX };
        arr[key1] = label1;
        arr[key2] = label2;
        arr[key3] = label3;
        newData.push(arr);
      });
      const sourceData = newData;
      const fields = [key1, key2, key3];

      const dv = new DataSet.View().source(sourceData);
      dv.transform({
        type: 'fold',
        fields,
        key: 'label',
        value: 'value',
      });

      return dv.rows;
    },

    // 当训练监控无法返回数据时，写入为0的数据
    getEmptyData() {
      const x1 = this.$date.minusAfterMs(12);
      const x2 = this.$date.minusAfterMs(9);
      const x3 = this.$date.minusAfterMs(6);
      const x4 = this.$date.minusAfterMs(3);
      const newData = [];
      newData.push({ key: x1, value: 0 });
      newData.push({ key: x2, value: 0 });
      newData.push({ key: x3, value: 0 });
      newData.push({ key: x4, value: 0 });
      return newData;
    },

    // 两条线的图 获取空数据用该方法，因为返回结构不同
    getEmptyData_twoline() {
      const x1 = this.$date.minusAfterMsToMs(12);
      const x2 = this.$date.minusAfterMsToMs(9);
      const x3 = this.$date.minusAfterMsToMs(6);
      const x4 = this.$date.minusAfterMsToMs(3);
      const newData = [];
      newData.push([x1, 0]);
      newData.push([x2, 0]);
      newData.push([x3, 0]);
      newData.push([x4, 0]);
      return newData;
    },

    // 新版echart
    // 获取此刻的时间戳
    getCurrentTime() {
      return new Date().getTime();
    },

    // 当监控返回数据为空时，x轴数据都为0
    getXaxisEmptyData() {
      const x1 = this.$date.minusAfterMs(3600);
      const x2 = this.$date.minusAfterMs(2700);
      const x3 = this.$date.minusAfterMs(1800);
      const x4 = this.$date.minusAfterMs(900);
      const x5 = this.$date.minusAfterMs(0);
      const newData = [x1, x2, x3, x4, x5];
      return newData;
    },

    // 清洗从普罗米修斯拉到的数据，提取出x轴数组和y轴数组（供echarts图表使用）
    // 输出结果 => 适用于: CPU使用率，GPU使用率等y轴单位为%的图表，GPU温度，GPU能耗 ==> 四舍五入取整
    getMonitorRatioData(originData) {
      const Xaxis = [];
      const Yaxis = [];
      originData.forEach((item) => {
        Xaxis.push(this.$date.unixTime(item[0]));
        Yaxis.push(Math.round(item[1]));
      });
      return [Xaxis, Yaxis];
    },

    // 输出结果 => 适用于: GPU内存总量，GPU内存使用量 ==> 将M，除以1024，转化成G
    getMonitorMemoryData(originData) {
      const Xaxis = [];
      const Yaxis = [];
      originData.forEach((item) => {
        Xaxis.push(this.$date.unixTime(item[0]));
        Yaxis.push(Math.round(Math.round(item[1]) / 1073741824 * 100) / 100);
      });
      return [Xaxis, Yaxis];
    },

    // 输出结果 => 适用于: GPU内存使用量 ==> 将M，除以1024再除以100，转化成G (后端没时间改，暂时这样写)
    getMonitorMemoryData2(originData) {
      const Xaxis = [];
      const Yaxis = [];
      originData.forEach((item) => {
        Xaxis.push(this.$date.unixTime(item[0]));
        Yaxis.push(Math.round(Math.round(item[1]) / 1024 / 100 * 100) / 100);
      });
      return [Xaxis, Yaxis];
    },

    // 输出结果 => 适用于: 网络监控图表，硬盘监控图表 ==> 除以1000000后保留三位小数
    getMonitorNetworkData(originData) {
      const Xaxis = [];
      const Yaxis = [];
      originData.forEach((item) => {
        Xaxis.push(this.$date.unixTime(item[0]));
        Yaxis.push(Math.round(item[1] / 1000000 * 1000) / 1000); // 保留三位小数
      });
      return [Xaxis, Yaxis];
    },
  }
};
