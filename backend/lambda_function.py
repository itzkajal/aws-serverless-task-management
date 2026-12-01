
import json
import boto3
import uuid
import os

from datetime import datetime, timezone
from decimal import Decimal


# CONNECT TO DYNAMODB
dynamodb = boto3.resource("dynamodb")

TABLE_NAME = os.environ.get(
    "TABLE_NAME",
    "TaskManagementDB"
)

table = dynamodb.Table(TABLE_NAME)


# COMMON RESPONSE FUNCTION
def response(status_code, body):

    return {
        "statusCode": status_code,

        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "content-type",
            "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS"
        },

        "body": json.dumps(body, default=str)
    }


# MAIN LAMBDA HANDLER
def lambda_handler(event, context):

    try:

        # GET HTTP METHOD
        method = event["requestContext"]["http"]["method"]

        # GET PATH PARAMETERS
        path_params = event.get("pathParameters") or {}

        task_id = path_params.get("taskId")


        # CREATE TASK
        if method == "POST":

            body = json.loads(event.get("body") or "{}")

            title = body.get("title", "").strip()

            if not title:
                return response(
                    400,
                    {"error": "Task title is required"}
                )

            if len(title) > 200:
                return response(
                    400,
                    {"error": "Task title must be 200 characters or fewer"}
                )

            # GENERATE UNIQUE TASK ID
            task_id = str(uuid.uuid4())

            # CREATE TASK OBJECT
            task = {
                "taskId": task_id,
                "title": title,
                "completed": False,
                "createdAt": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            # SAVE TASK IN DYNAMODB
            table.put_item(Item=task)

            # RETURN SUCCESS RESPONSE
            return response(
                201,
                {
                    "message": "Task created successfully",
                    "task": task
                }
            )


        # READ ALL TASKS
        elif method == "GET" and not task_id:

            result = table.scan()

            tasks = result.get("Items", [])

            # HANDLE ADDITIONAL PAGES
            while "LastEvaluatedKey" in result:

                result = table.scan(
                    ExclusiveStartKey=result["LastEvaluatedKey"]
                )

                tasks.extend(result.get("Items", []))

            # SORT TASKS BY CREATION TIME
            tasks.sort(
                key=lambda item: item.get("createdAt", ""),
                reverse=True
            )

            return response(
                200,
                {
                    "message": "Tasks fetched successfully",
                    "tasks": tasks
                }
            )


        # UPDATE TASK
        elif method == "PUT" and task_id:

            body = json.loads(event.get("body") or "{}")

            # CHECK WHETHER TASK EXISTS
            existing = table.get_item(
                Key={"taskId": task_id}
            )

            if "Item" not in existing:
                return response(
                    404,
                    {"error": "Task not found"}
                )

            update_fields = []
            expression_values = {}
            expression_names = {}

            # UPDATE TASK TITLE
            if "title" in body:

                title = body["title"]

                if not isinstance(title, str):
                    return response(
                        400,
                        {"error": "Title must be a string"}
                    )

                title = title.strip()

                if not title or len(title) > 200:
                    return response(
                        400,
                        {"error": "Title must contain 1 to 200 characters"}
                    )

                update_fields.append("#title = :title")

                expression_names["#title"] = "title"

                expression_values[":title"] = title

            # UPDATE COMPLETION STATUS
            if "completed" in body:

                completed = body["completed"]

                if not isinstance(completed, bool):
                    return response(
                        400,
                        {"error": "Completed must be true or false"}
                    )

                update_fields.append("#completed = :completed")

                expression_names["#completed"] = "completed"

                expression_values[":completed"] = completed

            if not update_fields:
                return response(
                    400,
                    {"error": "No valid fields provided"}
                )

            # UPDATE DYNAMODB ITEM
            result = table.update_item(
                Key={"taskId": task_id},

                UpdateExpression="SET " + ", ".join(update_fields),

                ExpressionAttributeNames=expression_names,

                ExpressionAttributeValues=expression_values,

                ReturnValues="ALL_NEW"
            )

            return response(
                200,
                {
                    "message": "Task updated successfully",
                    "task": result["Attributes"]
                }
            )


        # DELETE TASK
        elif method == "DELETE" and task_id:

            existing = table.get_item(
                Key={"taskId": task_id}
            )

            if "Item" not in existing:
                return response(
                    404,
                    {"error": "Task not found"}
                )

            table.delete_item(
                Key={"taskId": task_id}
            )

            return response(
                200,
                {
                    "message": "Task deleted successfully"
                }
            )


        # INVALID ROUTE
        else:

            return response(
                400,
                {"error": "Invalid HTTP method or route"}
            )


    except Exception as error:

        print("ERROR:", str(error))

        return response(
            500,
            {"error": "Internal server error"}
        )
