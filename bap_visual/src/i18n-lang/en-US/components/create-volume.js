export default {
  title: 'create volume',
  appTitle: 'add volume to application "{name}"',
  nameError: 'the name must start/end with a letter or number, and cannot contain special characters other than "." or "-".',
  nameDuplicateError: 'name duplicate',
  noty: {
    success: 'create volume "{name}" successfully',
    error: 'fail to create volume "{name}", message: {message}',
    errorWithoutName: 'fail to create volume, message: {message}'
  },
  storageAccess: {
    label: 'storage access',
    tooltip: 'volume type is set by the platform administrator to define the type of storage the user can choose',
    selector: 'selector',
    aStorageSource: 'a storage source',
    sourceMatchLabel: 'storage source match label',
    addSourceMatchLabel: 'please add storage source match label',
    selectStorageSource: 'select storage source',
    storageSourceHelpText: 'please contact the platform administrator to confirm if there are available storage sources',
    selectStorageClass: 'select storage class',
    storageClassHelpText: 'ask people with storage privileges to create storage types in the infrastructure\'s storage',
    search: 'search storage classes'
  },
  volumeName: {
    label: 'volume name',
    tooltip: 'the unique name for this volume in the current tenant'
  },
  readWriteOnce: {
    label: 'read write once',
    tooltip: 'current volume enable access permission for read write once',
    enable: 'enable',
    disable: 'disable'
  },
  capacity: {
    label: 'capacity',
    tooltip: 'current volume capacity number'
  },
  label: {
    label: 'label',
    tooltip: 'set labels for the volume for queries'
  }
}
