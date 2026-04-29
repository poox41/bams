export default {
  title: 'create storage source',
  nameError: 'the name must start/end with a letter or number, and cannot contain special characters other than "." or "-".',
  nameDuplicateError: 'name duplicate',
  pathDuplicateError: 'the path in server address has been used, please confirm and fill in again.',
  noty: {
    success: 'create storage source "{name}" successfully',
    error: 'fail to create storage source "{name}", message: {message}',
    errorWithoutName: 'fail to create storage source, message: {message}'
  },
  nfsvers: 'NFS Version Option',
  nfsversHelper: 'The NFS Version value can be queried in the NFS server by the command "nfsstat-s". When the query version value is 3, the filling value can be 3 or 4; when the query version value is 4, the filling value can not be filled in or 4',
  accessType: {
    label: 'access type',
    tooltip: 'type of storage source access storage resource',
    types: {
      custom: 'custom',
      nfs: 'NFS',
      smb: 'SMB'
    },
    nfs: {
      serverAddress: 'server address',
      path: 'path'
    },
    smb: {
      smbServerAddress: 'server address',
      dirName: 'SMB Share Name',
      secret: 'secret',
      secretEmpty: 'No secret available',
      secretPlaceholder: 'Please select a appropriate secret in the {namespace} tenant'
    },
    custom: {
      accessTypeName: 'acces type name',
      parameter: 'parameter'
    }
  },
  sourceName: {
    label: 'source name',
    tooltip: 'the unique name for this storage source in the current tenant'
  },
  readWriteOnce: {
    label: 'read write once',
    tooltip: 'current storage source enable access permission for read write once',
    enable: 'enable',
    disable: 'disable'
  },
  capacity: {
    label: 'pre-allocated capacity',
    tooltip: 'The capacity of the plan allocated to the storage source',
    error: 'pre-allocated capacity can not be zero',
    helperText: 'The pre allocated capacity can not be greater than the capacity allocated by the storage server to the corresponding directory.'
  },
  label: {
    label: 'label',
    tooltip: 'set labels for the storage source for queries and matching'
  },
  reclaimPolicy: {
    label: 'reclaim policy',
    tooltip: 'whether data in storage source persist or not when storage volume is deleted'
  }
}
