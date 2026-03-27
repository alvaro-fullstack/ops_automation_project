pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'ops-automation-api'
        DOCKER_TAG = "v${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                // Checkout code from repository
                checkout scm
            }
        }

        stage('Install Dependencies & Lint') {
            steps {
                // Install flake8 for basic testing/linting
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install flake8
                    flake8 app/ --count --select=E9,F63,F7,F82 --show-source --statistics
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    echo "Building Docker image: ${DOCKER_IMAGE}:${DOCKER_TAG}"
                    sh "docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} -t ${DOCKER_IMAGE}:latest ."
                }
            }
        }

        stage('Deploy (Docker Compose)') {
            steps {
                script {
                    echo "Deploying the stack using docker-compose..."
                    sh "docker-compose down"
                    sh "docker-compose up -d --build"
                }
            }
        }
    }

    post {
        always {
            echo 'Pipeline has finished.'
        }
        success {
            echo 'Deployment Successful!'
            // Here we could add a slack notification or email
        }
        failure {
            echo 'Deployment Failed. Please check the logs.'
        }
    }
}
