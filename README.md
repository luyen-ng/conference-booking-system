# Conference Room Booking System
*[Video demo](URL "https://drive.google.com/file/d/1MplW7BjyKh91eM9NoQvU4hIgqiiKQxeU/view?usp=sharing") (Please turn on the captions to see the subtitles)*

## Project Overview
The project implements a scalable Conference Room Booking System using a cloud-native microservices architecture. The system allows authenticated users to browse conference rooms at different locations and book a room for a full day.
The final booking price is dynamically calculated based on the forecasted weather temperature, which affects heating or cooling costs.

## System Architecture
The system follows a microservices-based architecture, where each core business function is implemented as an independent service.
![System Architecture](assets/System%20Architecture.png)

**Key Components:**
- **Frontend:** A React.js Single Page Application (SPA) served via Nginx providing a user-friendly interface.
- **API Gateway:** An AWS Application Load Balancer (ALB) acts as the single entry point, routing traffic to specific microservices based on URL paths.
- **Backend Services:** Four independent services built with Python (FastAPI) running on AWS ECS Fargate:
- **User Service:** Handles registration and login via JWT Authentication.
  - **Room Service:** Manages room details and location data.
  - **Weather Service:** Provides simulated weather forecasts.
  - **Booking Service:** Processes reservations and calculates costs based on weather conditions.
- **Data Layer:** A centralized MongoDB Atlas cluster stores data across distinct collections (users, rooms, locations, bookings).

## Technologies Used
|Category|Technologies|
|--------|------------|
|Frontend|JavaScript (React.js)| 
|Backend|Python (FastAPI)|
|Database|MongoDB Atlas (Database-as-a-Service)|
|Infrastructure|AWS ECS (Fargate), AWS ECR, AWS ALB, VPC|
|Containerisation|Docker|
|CI/CD|GitHub Actions|
|Testing|Pytest|

## CI/CD Pipeline
To ensure rapid and reliable delivery, the project utilizes a CI/CD pipeline powered by GitHub Actions. The pipeline automates the process from code commit to production deployment with the following stages:
1. **Continuous Integration (Test):** Triggered by a push to the main branch, the pipeline runs pytest for the Weather Service. If the health check fails, the pipeline stops to prevent faulty code deployment.
2. **Continuous Delivery (Build & Push):** Upon passing tests, Docker images are built for all five services. Images are tagged with the GitHub Commit SHA and pushed to AWS Elastic Container Registry (ECR).
3. **Continuous Deployment (Deploy):** The pipeline executes an AWS command to force a new deployment on the ECS cluster, pulling new images and updating containers with zero downtime.

> The GitHub Actions workflow is currently disabled because AWS credentials and secrets
have been removed for security reasons.
> The system was previously deployed successfully to AWS via this pipeline.