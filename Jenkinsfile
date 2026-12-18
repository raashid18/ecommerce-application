pipeline {
    agent any

    environment {
        BACKEND_IMAGE  = "ecommerce-backend:${env.BUILD_NUMBER}"
        FRONTEND_IMAGE = "ecommerce-frontend:${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies & Unit Tests') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r backend/requirements.txt
                    pytest tests/
                '''
            }
        }

        stage('SonarQube Analysis') {
            steps {
                withSonarQubeEnv('SonarQube') {
                    sh 'sonar-scanner || echo "Install sonar-scanner CLI or configure Global Tool"'
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 2, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: false
                }
            }
        }

        stage('Docker Build') {
            steps {
                sh """
                    docker build -t ${BACKEND_IMAGE} ./backend
                    docker build -t ${FRONTEND_IMAGE} ./frontend
                """
            }
        }

        stage('Trivy Security Scan') {
            steps {
                sh """
                    trivy image --exit-code 0 --severity HIGH,CRITICAL ${BACKEND_IMAGE}
                    trivy image --exit-code 0 --severity HIGH,CRITICAL ${FRONTEND_IMAGE}
                """
            }
        }
    }

    post {
        always {
            echo "Pipeline #${env.BUILD_NUMBER} finished with status: ${currentBuild.currentResult}"
        }
    }
}

