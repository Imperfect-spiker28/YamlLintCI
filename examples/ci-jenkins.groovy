pipeline {
  agent any
  stages {
    stage('YamlLintCI') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
