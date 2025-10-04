pipeline {
    agent any
    environment {
        DOCKERHUB_USER = 'yourusername'  // Replace with your Docker Hub username
        REPO = 'ml-object-detection'
        TAG = 'latest'
        KUBECONFIG = '/var/jenkins_home/.kube/config'  // Assumes kubeconfig in Jenkins
    }
    stages {
        stage('Checkout') {
            steps {
                git url: 'https://github.com/yourusername/ml-object-detection-k8s.git', branch: 'main'
            }
        }
        stage('Test') {
            steps {
                sh 'cd app && python src/test_inference.py'
            }
        }
        stage('Build Docker Image') {
            steps {
                sh "docker build -t ${DOCKERHUB_USER}/${REPO}:${TAG} ."
            }
        }
        stage('Push Image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-secret', usernameVariable: 'USER', passwordVariable: 'PASS')]) {
                    sh "echo \$PASS | docker login -u \$USER --password-stdin"
                    sh "docker push ${DOCKERHUB_USER}/${REPO}:${TAG}"
                }
            }
        }
        stage('Deploy to Kubernetes') {
            steps {
                sh 'kubectl apply -f k8s/ml-app/'
                sh 'kubectl rollout status deployment/ml-object-detection'
            }
        }
    }
    post {
        always {
            sh 'docker logout'
        }
    }
}
# ml-object-detection-k8s
# ml-object-detection-k8s
