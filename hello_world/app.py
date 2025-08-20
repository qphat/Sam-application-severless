# Runtime: Python 3.7
import os
import json
import boto3
import logging
from datetime import datetime
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

session = boto3.Session()
dynamodb = session.resource("dynamodb")

# DynamoDB table name (khớp với template.yaml nếu bạn tạo bằng SAM)
table_name = 'app_table'
app_table = dynamodb.Table(table_name)


def lambda_handler(event, context):
    print('Received event: ' + json.dumps(event, indent=2))

    msg = 'Template message created'

    queryStringParameters = event.get('queryStringParameters')
    if queryStringParameters is not None:
        id = queryStringParameters.get('id')
        if id is not None:
            # gọi DynamoDB để check
            str_id = str(id)
            item = get_item(str_id)
            if item:
                msg = f"Table found. Item: {json.dumps(item)}"
            else:
                msg = f"Table found but no item with id={id}"

    response = {
        'statusCode': '200',
        'body': msg,
        'headers': {
            'Content-Type': 'application/json',
        }
    }

    return response


def get_item(id):
    try:
        ret = app_table.get_item(Key={'id': id})
        logger.info({"operation": "query a item", "details": ret})

        if 'Item' not in ret:
            print("I found the table but there is no item in it with this id.")
            return None

        return ret['Item']

    except ClientError as err:
        logger.debug({"operation": "query a item", "details": err})
        if err.response['Error']['Code'] == 'ResourceNotFoundException':
            print("I didn't find the table, did you create it in template.yaml and deploy?")
        return None
