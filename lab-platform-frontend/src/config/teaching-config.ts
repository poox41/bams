export interface TeachingClassConfig {
    id: string
    name: string
    gradeName: string
    teacherUsername: string
    studentUsernames: string[]
    courseIds: string[]
    machineRoom?: string
    weeklySlot?: string
  }
  
  export interface TeachingCourseConfig {
    id: string
    name: string
    teacherUsername: string
    classIds: string[]
    spaceId: string
    description?: string
  }
  
  const defaultSpaceId = import.meta.env.VITE_DEFAULT_SPACE_ID || ''
  
  export const teachingConfig = {
    classes: [
      {
        id: 'class-ai-01',
        name: '2024级人工智能1班',
        gradeName: '2024级',
        teacherUsername: 'teacher001',
        studentUsernames: ['student001'],
        courseIds: ['course-ai-dev'],
        machineRoom: '机房A',
        weeklySlot: '每周一 第1-2节',
      },
      {
        id: 'class-ai-02',
        name: '2024级人工智能2班',
        gradeName: '2024级',
        teacherUsername: 'teacher001',
        studentUsernames: [],
        courseIds: ['course-ai-dev'],
        machineRoom: '机房A',
        weeklySlot: '每周二 第1-2节',
      },
      {
        id: 'class-ai-03',
        name: '2024级人工智能3班',
        gradeName: '2024级',
        teacherUsername: 'teacher001',
        studentUsernames: [],
        courseIds: ['course-ai-dev'],
        machineRoom: '机房A',
        weeklySlot: '每周三 第1-2节',
      },
      {
        id: 'class-ai-04',
        name: '2024级人工智能4班',
        gradeName: '2024级',
        teacherUsername: 'teacher001',
        studentUsernames: [],
        courseIds: ['course-ai-dev'],
        machineRoom: '机房B',
        weeklySlot: '每周四 第1-2节',
      },
      {
        id: 'class-ai-05',
        name: '2024级人工智能5班',
        gradeName: '2024级',
        teacherUsername: 'teacher001',
        studentUsernames: [],
        courseIds: ['course-ai-dev'],
        machineRoom: '机房B',
        weeklySlot: '每周五 第1-2节',
      },
    ] as TeachingClassConfig[],
  
    courses: [
      {
        id: 'course-ai-dev',
        name: '人工智能开发实训课程',
        teacherUsername: 'teacher001',
        classIds: [
          'class-ai-01',
          'class-ai-02',
          'class-ai-03',
          'class-ai-04',
          'class-ai-05',
        ],
        spaceId: defaultSpaceId,
        description:
          '面向人工智能实验教学场景，支持在线代码开发、模型训练与推理验证。',
      },
    ] as TeachingCourseConfig[],
  }
  