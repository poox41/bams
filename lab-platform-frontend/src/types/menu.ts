export type AppRole = 'student' | 'admin'

export interface AppMenuItem {
  key: string
  title: string
  icon?: string
  path?: string
  name?: string
  roles: AppRole[]
  children?: AppMenuItem[]
  hidden?: boolean
}
