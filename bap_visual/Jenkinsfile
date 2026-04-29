pipeline {
    agent {
        label 'Slave-01'
    }
  stages {
    stage('构建') {
      steps {
        sh '''
            IMAGE_VERSION=`date '+%y%m%d%H%M'`-B$BUILD_NUMBER
            docker build -t 192.168.1.145/dps-api/dps-webapp-fronted:v0.0.$IMAGE_VERSION .
            docker push 192.168.1.145/dps-api/dps-webapp-fronted:v0.0.$IMAGE_VERSION
        '''
      }
    }
  }
}

