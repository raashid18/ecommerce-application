pipeline {
    agent any

    environment {
        AWS_REGION                  = "ap-south-1"
        AWS_SHARED_CREDENTIALS_FILE = "/var/jenkins_home/.aws/credentials"
        AWS_CONFIG_FILE             = "/var/jenkins_home/.aws/config"

        ECR_REGISTRY                = "671096491205.dkr.ecr.ap-south-1.amazonaws.com"
        BACKEND_ECR_REPO            = "ecommerce-backend"
        FRONTEND_ECR_REPO           = "ecommerce-frontend"

        // Separate GitOps repo watched by Argo CD (ecommerce-dev)
        GITOPS_REPO_PATH            = "github.com/raashid18/devops-gitops.git"
        GITOPS_BRANCH               = "main"
        GITOPS_K8S_PATH             = "k8s/base"

        // Local build tags
        BACKEND_IMAGE               = "ecommerce-backend:${env.BUILD_NUMBER}"
        FRONTEND_IMAGE              = "ecommerce-frontend:${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout App Repo') {
            steps {
                checkout scm
                script {
                    env.SHORT_SHA = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                }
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

        stage('Push Images to ECR') {
            steps {
                sh """
                    aws ecr get-login-password --region ${AWS_REGION} | \
                        docker login --username AWS --password-stdin ${ECR_REGISTRY}

                    docker tag ${BACKEND_IMAGE}  ${ECR_REGISTRY}/${BACKEND_ECR_REPO}:${SHORT_SHA}
                    docker tag ${FRONTEND_IMAGE} ${ECR_REGISTRY}/${FRONTEND_ECR_REPO}:${SHORT_SHA}

                    docker push ${ECR_REGISTRY}/${BACKEND_ECR_REPO}:${SHORT_SHA}
                    docker push ${ECR_REGISTRY}/${FRONTEND_ECR_REPO}:${SHORT_SHA}
                """
            }
        }

        stage('Update GitOps Repo (Trigger Argo CD)') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'github-pat',
                    usernameVariable: 'GIT_USER',
                    passwordVariable: 'GIT_PASS'
                )]) {
                    sh """
                        rm -rf devops-gitops
                        git clone -b ${GITOPS_BRANCH} https://\${GIT_USER}:\${GIT_PASS}@${GITOPS_REPO_PATH} devops-gitops
                        cd devops-gitops

                        # Update image tags in k8s/base/backend.yaml and frontend.yaml
                        sed -i.bak "s|image: .*${BACKEND_ECR_REPO}:.*|image: ${ECR_REGISTRY}/${BACKEND_ECR_REPO}:${SHORT_SHA}|g" ${GITOPS_K8S_PATH}/backend.yaml
                        sed -i.bak "s|image: .*${FRONTEND_ECR_REPO}:.*|image: ${ECR_REGISTRY}/${FRONTEND_ECR_REPO}:${SHORT_SHA}|g" ${GITOPS_K8S_PATH}/frontend.yaml
                        rm -f ${GITOPS_K8S_PATH}/backend.yaml.bak ${GITOPS_K8S_PATH}/frontend.yaml.bak

                        git config user.name "jenkins-bot"
                        git config user.email "jenkins@local"
                        git add ${GITOPS_K8S_PATH}/backend.yaml ${GITOPS_K8S_PATH}/frontend.yaml

                        if git diff --staged --quiet; then
                            echo "No image tag changes in devops-gitops."
                        else
                            git commit -m "ci: bump backend & frontend images to ${SHORT_SHA}"
                            git push https://\${GIT_USER}:\${GIT_PASS}@${GITOPS_REPO_PATH} HEAD:${GITOPS_BRANCH}
                        fi
                    """
                }
            }
        }
    }

    post {
        always {
            sh 'rm -rf devops-gitops'
            echo "Pipeline #${env.BUILD_NUMBER} (${env.SHORT_SHA}) finished with status: ${currentBuild.currentResult}"
        }
    }
}

