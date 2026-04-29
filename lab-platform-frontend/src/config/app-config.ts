export const appConfig = {
  apiPrefix: import.meta.env.VITE_API_PREFIX || '/api',

  defaultOrgId: import.meta.env.VITE_DEFAULT_ORG_ID || '',
  defaultSpaceId: import.meta.env.VITE_DEFAULT_SPACE_ID || '',
  forceContext: String(import.meta.env.VITE_FORCE_CONTEXT || 'false') === 'true',

  studentDefaultFrameworkId: import.meta.env.VITE_STUDENT_DEFAULT_FRAMEWORK_ID || '',
  studentDefaultDatasetId: import.meta.env.VITE_STUDENT_DEFAULT_DATASET_ID || '',
  studentDefaultDatasetName: import.meta.env.VITE_STUDENT_DEFAULT_DATASET_NAME || '',
  studentDefaultTemplateId: import.meta.env.VITE_STUDENT_DEFAULT_TEMPLATE_ID || '',
  studentDefaultUploadId: import.meta.env.VITE_STUDENT_DEFAULT_UPLOAD_ID || '',
  studentDefaultProjectType: 'notebook',

  workbenchBaseUrl: import.meta.env.VITE_WORKBENCH_BASE_URL || '',
  studentProjectNamePrefix: import.meta.env.VITE_STUDENT_PROJECT_NAME_PREFIX || 'exp',
}
