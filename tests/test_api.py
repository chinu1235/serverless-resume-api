import json
from unittest.mock import Mock
import pytest
from src import handler
from scripts.seed import seed

@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.delenv('TABLE_NAME', raising=False)

def event(section, method='GET'):
    return {'httpMethod':method,'pathParameters':{'section':section}}

@pytest.mark.parametrize('section',['personal','experience','education','skills'])
def test_sections(section):
    result=handler.handler(event(section),None)
    assert result['statusCode']==200
    assert json.loads(result['body'])==handler.load_resume()[section]

def test_unknown():
    assert handler.handler(event('bad'),None)['statusCode']==404

def test_method():
    assert handler.handler(event('personal','POST'),None)['statusCode']==405

def test_missing_path():
    assert handler.handler({'httpMethod':'GET'},None)['statusCode']==404

def test_database(monkeypatch):
    table=Mock(); table.get_item.return_value={'Item':{'payload':'["AWS"]'}}
    monkeypatch.setenv('TABLE_NAME','test'); monkeypatch.setattr(handler,'get_table',lambda:table)
    assert json.loads(handler.handler(event('skills'),None)['body'])==['AWS']
    table.get_item.assert_called_once_with(Key={'pk':'RESUME#PRIMARY','sk':'skills'},ConsistentRead=True)

def test_missing_item(monkeypatch):
    table=Mock(); table.get_item.return_value={}
    monkeypatch.setenv('TABLE_NAME','test'); monkeypatch.setattr(handler,'get_table',lambda:table)
    assert handler.handler(event('skills'),None)['statusCode']==404

def test_database_error(monkeypatch):
    table=Mock(); table.get_item.side_effect=RuntimeError('secret')
    monkeypatch.setenv('TABLE_NAME','test'); monkeypatch.setattr(handler,'get_table',lambda:table)
    result=handler.handler(event('skills'),None)
    assert result['statusCode']==503 and 'secret' not in result['body']

def test_seed():
    table=Mock(); seed(table,handler.load_resume())
    assert table.put_item.call_count==4
    assert {c.kwargs['Item']['sk'] for c in table.put_item.call_args_list}==set(handler.load_resume())
