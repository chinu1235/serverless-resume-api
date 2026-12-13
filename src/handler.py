"""Read-only resume REST API; JSON defines the supported sections."""
import json
import os
from pathlib import Path
from functools import lru_cache

@lru_cache(maxsize=1)
def load_resume():
    return json.loads(Path(__file__).with_name('resume.json').read_text(encoding='utf-8'))

def response(status, data):
    return {'statusCode': status, 'headers': {'Content-Type': 'application/json', 'Cache-Control': 'no-store'}, 'body': json.dumps(data)}

def get_table():
    import boto3
    return boto3.resource('dynamodb').Table(os.environ['TABLE_NAME'])

def handler(event, context):
    if event.get('httpMethod') != 'GET':
        return response(405, {'error': 'Method not allowed'})
    section = event.get('pathParameters') or {}
    section = section.get('section')
    resume = load_resume()
    if section not in resume:
        return response(404, {'error': 'Unknown resume section'})
    if not os.environ.get('TABLE_NAME'):
        return response(200, resume[section])
    try:
        item = get_table().get_item(Key={'pk': 'RESUME#PRIMARY', 'sk': section}, ConsistentRead=True).get('Item')
        if item is None:
            return response(404, {'error': 'Resume section not seeded'})
        return response(200, json.loads(item['payload']))
    except Exception:
        import logging
        logging.exception('Resume read failed')
        return response(503, {'error': 'Service unavailable'})
