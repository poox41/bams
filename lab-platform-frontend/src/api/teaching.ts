import { getAdminUsers, type AdminUserItem } from './admin'
import { getRoleName, getSpaceId, getUsername } from '@/utils/storage'
import {
  teachingConfig,
  type TeachingClassConfig,
  type TeachingCourseConfig,
} from '@/config/teaching-config'

export interface TeachingProjectRecord {
  id: string
  courseId: string
  name: string
  description: string
  defaultTemplateId?: string
  enabled: boolean
  createdAt: string
  createdBy: string
  updatedAt: string
}

export interface TeachingAssignmentRecord {
  courseId: string
  classId: string
  projectId: string
  assignedAt: string
  assignedBy: string
}

export interface TeacherClassView {
  id: string
  name: string
  gradeName: string
  teacherUsername: string
  courseIds: string[]
  machineRoom?: string
  weeklySlot?: string
  configuredStudentCount: number
  actualStudentCount: number
  courses: TeachingCourseConfig[]
  students: AdminUserItem[]
  assignedProjectCount: number
}

export interface TeacherAssignmentView {
  classId: string
  className: string
  courseId: string
  courseName: string
  projectId: string
  projectName: string
  assignedAt: string
  assignedBy: string
}

export interface StudentAssignedProjectView {
  classId: string
  className: string
  courseId: string
  courseName: string
  projectId: string
  projectName: string
  projectDescription: string
  defaultTemplateId?: string
}

function projectStorageKey() {
  const spaceId = getSpaceId() || 'default-space'
  return `teaching-projects:${spaceId}`
}

function assignmentStorageKey() {
  const spaceId = getSpaceId() || 'default-space'
  return `teaching-project-assignments:${spaceId}`
}

function loadProjects(): TeachingProjectRecord[] {
  try {
    const raw = localStorage.getItem(projectStorageKey())
    if (!raw) return []
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

function saveProjects(records: TeachingProjectRecord[]) {
  localStorage.setItem(projectStorageKey(), JSON.stringify(records))
}

function loadAssignmentRecords(): TeachingAssignmentRecord[] {
  try {
    const raw = localStorage.getItem(assignmentStorageKey())
    if (!raw) return []
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

function saveAssignmentRecords(records: TeachingAssignmentRecord[]) {
  localStorage.setItem(assignmentStorageKey(), JSON.stringify(records))
}

function currentTeacherUsername() {
  return getUsername() || ''
}

function roleName() {
  return getRoleName() || ''
}

function createId(prefix: string) {
  return `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`
}

function getClassById(classId: string) {
  return teachingConfig.classes.find((item) => item.id === classId) || null
}

function getCourseById(courseId: string) {
  return teachingConfig.courses.find((item) => item.id === courseId) || null
}

function getProjectById(projectId: string) {
  return loadProjects().find((item) => item.id === projectId) || null
}

export function getTeacherClassesConfig(): TeachingClassConfig[] {
  const username = currentTeacherUsername()
  return teachingConfig.classes.filter((item) => item.teacherUsername === username)
}

export function getTeacherCoursesConfig(): TeachingCourseConfig[] {
  const username = currentTeacherUsername()
  return teachingConfig.courses.filter((item) => item.teacherUsername === username)
}

export function getTeacherProjects(courseId?: string): TeachingProjectRecord[] {
  const username = currentTeacherUsername()
  const teacherCourseIds = new Set(getTeacherCoursesConfig().map((item) => item.id))

  return loadProjects()
    .filter((item) => item.createdBy === username)
    .filter((item) => teacherCourseIds.has(item.courseId))
    .filter((item) => !courseId || item.courseId === courseId)
    .sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)))
}

export function createTeacherProject(payload: {
  courseId: string
  name: string
  description: string
  defaultTemplateId?: string
}) {
  const username = currentTeacherUsername()
  const now = String(Date.now())
  const records = loadProjects()

  const exists = records.some(
    (item) =>
      item.courseId === payload.courseId &&
      item.name.trim() === payload.name.trim() &&
      item.createdBy === username,
  )

  if (exists) {
    throw new Error('当前课程下已存在同名实验项目')
  }

  const newRecord: TeachingProjectRecord = {
    id: createId('project'),
    courseId: payload.courseId,
    name: payload.name.trim(),
    description: payload.description.trim(),
    defaultTemplateId: payload.defaultTemplateId || '',
    enabled: true,
    createdAt: now,
    createdBy: username,
    updatedAt: now,
  }

  records.push(newRecord)
  saveProjects(records)

  return newRecord
}

export function updateTeacherProject(payload: {
  id: string
  name: string
  description: string
  defaultTemplateId?: string
}) {
  const username = currentTeacherUsername()
  const records = loadProjects()
  const target = records.find((item) => item.id === payload.id && item.createdBy === username)

  if (!target) {
    throw new Error('未找到可编辑的实验项目')
  }

  target.name = payload.name.trim()
  target.description = payload.description.trim()
  target.defaultTemplateId = payload.defaultTemplateId || ''
  target.updatedAt = String(Date.now())

  saveProjects(records)
}

export function toggleTeacherProjectEnabled(projectId: string) {
  const username = currentTeacherUsername()
  const records = loadProjects()
  const target = records.find((item) => item.id === projectId && item.createdBy === username)

  if (!target) {
    throw new Error('未找到可操作的实验项目')
  }

  target.enabled = !target.enabled
  target.updatedAt = String(Date.now())

  saveProjects(records)
}

export function deleteTeacherProject(projectId: string) {
  const username = currentTeacherUsername()
  const records = loadProjects()
  const target = records.find((item) => item.id === projectId && item.createdBy === username)

  if (!target) {
    throw new Error('未找到可删除的实验项目')
  }

  const nextProjects = records.filter((item) => item.id !== projectId)
  saveProjects(nextProjects)

  const nextAssignments = loadAssignmentRecords().filter((item) => item.projectId !== projectId)
  saveAssignmentRecords(nextAssignments)
}

export async function getTeacherClassesView(): Promise<TeacherClassView[]> {
  const teacherClasses = getTeacherClassesConfig()
  const assignments = loadAssignmentRecords()
  const allUsers = await getAdminUsers()

  return teacherClasses.map((classItem) => {
    const students = allUsers.filter(
      (item) =>
        item.role === 'student' &&
        classItem.studentUsernames.includes(item.username),
    )

    const courses = teachingConfig.courses.filter((course) =>
      classItem.courseIds.includes(course.id),
    )

    const assignedProjectCount = assignments.filter(
      (item) => item.classId === classItem.id,
    ).length

    return {
      id: classItem.id,
      name: classItem.name,
      gradeName: classItem.gradeName,
      teacherUsername: classItem.teacherUsername,
      courseIds: classItem.courseIds,
      machineRoom: classItem.machineRoom,
      weeklySlot: classItem.weeklySlot,
      configuredStudentCount: classItem.studentUsernames.length,
      actualStudentCount: students.length,
      courses,
      students,
      assignedProjectCount,
    }
  })
}

export async function getClassStudents(classId: string): Promise<AdminUserItem[]> {
  const classItem = getClassById(classId)
  if (!classItem) return []

  const allUsers = await getAdminUsers()

  return allUsers.filter(
    (item) =>
      item.role === 'student' &&
      classItem.studentUsernames.includes(item.username),
  )
}

export function getTeacherAssignments(): TeacherAssignmentView[] {
  const teacherCourseIds = new Set(getTeacherCoursesConfig().map((item) => item.id))
  const teacherClassIds = new Set(getTeacherClassesConfig().map((item) => item.id))

  return loadAssignmentRecords()
    .filter(
      (item) =>
        teacherCourseIds.has(item.courseId) &&
        teacherClassIds.has(item.classId),
    )
    .map((item) => {
      const classInfo = getClassById(item.classId)
      const courseInfo = getCourseById(item.courseId)
      const projectInfo = getProjectById(item.projectId)

      return {
        classId: item.classId,
        className: classInfo?.name || item.classId,
        courseId: item.courseId,
        courseName: courseInfo?.name || item.courseId,
        projectId: item.projectId,
        projectName: projectInfo?.name || item.projectId,
        assignedAt: item.assignedAt,
        assignedBy: item.assignedBy,
      }
    })
    .sort((a, b) => String(b.assignedAt).localeCompare(String(a.assignedAt)))
}

export function assignProjectToClass(payload: {
  classId: string
  courseId: string
  projectId: string
}) {
  const records = loadAssignmentRecords()
  const project = getProjectById(payload.projectId)

  if (!project) {
    throw new Error('实验项目不存在')
  }

  if (!project.enabled) {
    throw new Error('该实验项目已停用，不能下发')
  }

  const exists = records.some(
    (item) =>
      item.classId === payload.classId &&
      item.courseId === payload.courseId &&
      item.projectId === payload.projectId,
  )

  if (exists) {
    throw new Error('该实验项目已经下发到当前班级')
  }

  records.push({
    classId: payload.classId,
    courseId: payload.courseId,
    projectId: payload.projectId,
    assignedAt: String(Date.now()),
    assignedBy: currentTeacherUsername(),
  })

  saveAssignmentRecords(records)
}

export function removeProjectAssignment(payload: {
  classId: string
  courseId: string
  projectId: string
}) {
  const records = loadAssignmentRecords().filter(
    (item) =>
      !(
        item.classId === payload.classId &&
        item.courseId === payload.courseId &&
        item.projectId === payload.projectId
      ),
  )

  saveAssignmentRecords(records)
}

export function getCurrentStudentClassConfig(): TeachingClassConfig | null {
  const username = getUsername() || ''

  return (
    teachingConfig.classes.find((item) =>
      item.studentUsernames.includes(username),
    ) || null
  )
}

export function getCurrentStudentCoursesConfig(): TeachingCourseConfig[] {
  const classInfo = getCurrentStudentClassConfig()
  if (!classInfo) return []

  return teachingConfig.courses.filter((item) =>
    classInfo.courseIds.includes(item.id),
  )
}

export function getAssignedProjectsForCurrentStudent(): StudentAssignedProjectView[] {
  const currentRole = roleName()
  if (currentRole !== 'student') return []

  const classInfo = getCurrentStudentClassConfig()
  if (!classInfo) return []

  const courseMap = new Map(
    teachingConfig.courses.map((item) => [item.id, item]),
  )

  const projectMap = new Map(
    loadProjects().map((item) => [item.id, item]),
  )

  const assignments = loadAssignmentRecords().filter(
    (item) => item.classId === classInfo.id,
  )

  return assignments
    .map((item) => {
      const courseInfo = courseMap.get(item.courseId)
      const projectInfo = projectMap.get(item.projectId)
      if (!courseInfo || !projectInfo || !projectInfo.enabled) return null

      return {
        classId: classInfo.id,
        className: classInfo.name,
        courseId: courseInfo.id,
        courseName: courseInfo.name,
        projectId: projectInfo.id,
        projectName: projectInfo.name,
        projectDescription: projectInfo.description,
        defaultTemplateId: projectInfo.defaultTemplateId,
      }
    })
    .filter((item): item is StudentAssignedProjectView => !!item)
}
