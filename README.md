Serverless 3-Tier Task Management Application

A serverless Task Management Application built using AWS services.

- Architecture: 

User → Amazon S3 → API Gateway → AWS Lambda → Amazon DynamoDB

- AWS Services Used: 

  1. Amazon S3: Hosts the frontend website.
  2. Amazon API Gateway: Provides RESTful HTTP endpoints.
  3. AWS Lambda: Handles backend business logic using Python.
  4. Amazon DynamoDB: Stores task information.
  5. AWS IAM: Manages permissions between AWS services.
  6. Amazon CloudWatch: Monitors Lambda execution logs.

- Technologies

  1. HTML
  2. CSS
  3. JavaScript
  4. Python
  5. AWS

- Features

  1. Add new tasks
  2. View all tasks
  3. Mark tasks as completed
  4. Undo completed tasks
  5. Delete tasks


- Project Structure

lambda-3tier-app/

├── frontend/

│   ├── index.html

│   ├── style.css

│   └── app.js

└── backend/

|   └── lambda_function.py


- Deployment

1. Create a DynamoDB table.
2. Create an IAM role with the required DynamoDB permissions.
3. Deploy the Python backend using AWS Lambda.
4. Create API Gateway routes and integrate them with Lambda.
5. Configure CORS.
6. Host the frontend using an S3 static website.
7. Connect the frontend to the API Gateway endpoint.
