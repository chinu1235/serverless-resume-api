"""Seed the deployed table from the bundled JSON. Safe to repeat."""
import argparse
import json
from pathlib import Path

def seed(table, resume):
    for section, payload in resume.items():
        table.put_item(Item={'pk': 'RESUME#PRIMARY', 'sk': section, 'payload': json.dumps(payload)})

def main():
    import boto3
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--table', required=True)
    parser.add_argument('--region', required=True)
    args = parser.parse_args()
    data = json.loads((Path(__file__).resolve().parents[1]/'src/resume.json').read_text(encoding='utf-8'))
    seed(boto3.resource('dynamodb', region_name=args.region).Table(args.table), data)
    print(f'Seeded {len(data)} sections')

if __name__ == '__main__':
    main()
