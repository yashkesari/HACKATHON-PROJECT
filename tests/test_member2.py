import pytest
from flask import Flask
from services.assessment import assessment_bp
from services.translator import translator_bp
from services import member2_ai

@pytest.fixture
def client():
    app=Flask(__name__); app.config.update(TESTING=True,AI_MODE='mock')
    app.register_blueprint(assessment_bp); app.register_blueprint(translator_bp)
    return app.test_client()

def test_assess_mock(client):
    r=client.post('/api/assess',json={'answers':{'colour':'dark brown','symptoms':'unknown'}})
    assert r.status_code==200 and r.json['mode']=='mock'
    assert r.json['assessment']['possible_species']==[]

def test_assess_accepts_unknowns(client):
    r=client.post('/api/assess',json={'answers':{'colour':'unknown'}})
    assert r.status_code==200

def test_assess_rejects_non_json(client):
    assert client.post('/api/assess',data='no').status_code==400

def test_assess_rejects_non_string(client):
    assert client.post('/api/assess',json={'answers':{'colour':3}}).status_code==400

def test_assess_rejects_long_answer(client):
    assert client.post('/api/assess',json={'answers':{'symptoms':'x'*3001}}).status_code==400

def test_translate_mock(client):
    r=client.post('/api/translate',json={'text':'I was bitten 20 minutes ago','source_language':'English','target_language':'Hindi'})
    assert r.status_code==200 and 'MOCK TRANSLATION' in r.json['translated_text']

def test_translate_requires_fields(client):
    assert client.post('/api/translate',json={'text':'hello'}).status_code==400

def test_provider_failure_returns_503(client,monkeypatch):
    def fail(*args): raise member2_ai.ProviderError('unavailable')
    monkeypatch.setattr('services.assessment.assess_with_ai',fail)
    assert client.post('/api/assess',json={'answers':{}}).status_code==503
