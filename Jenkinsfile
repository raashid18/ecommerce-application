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
                script {
                    // Uses the Global Tool named 'SonarScanner' if configured; falls back to PATH
                    def scannerBin = 'sonar-scanner'
                    try {
                        def scannerHome = tool 'SonarScanner'
                        scannerBin = "${scannerHome}/bin/sonar-scanner"
                    } catch (Exception e) {
                        echo "Global tool 'SonarScanner' not configured, using system PATH"
                    }

                    withSonarQubeEnv('SonarQube') {
                        sh """
                            ${scannerBin} \
                              -Dsonar.projectKey=ecommerce-application \
                              -Dsonar.projectName="ecommerce-application" \
                              -Dsonar.sources=backend,frontend \
                              -Dsonar.tests=tests \
                              -Dsonar.exclusions=.venv/**,**/__pycache__/**
                        """
                    }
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
            sh """
                docker rmi -f ${BACKEND_IMAGE} ${FRONTEND_IMAGE} || true
            """
            echo "Pipeline #${env.BUILD_NUMBER} finished with status: ${currentBuild.currentResult}"
        }
    }
}

