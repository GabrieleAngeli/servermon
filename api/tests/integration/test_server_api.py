import pytest
from django.test import TestCase
from rest_framework.test import APIClient
from src.infrastructure.persistence.models import ServerModel


@pytest.mark.django_db
class TestServerAPI:
    def setup_method(self):
        self.client = APIClient()

    def test_list_servers_empty(self):
        response = self.client.get('/api/servers/')
        assert response.status_code == 200
        assert response.data == []

    def test_create_server(self):
        payload = {
            'name': 'test-srv',
            'host': '192.168.1.1',
            'port': 22,
            'environment': 'production',
            'description': 'Test'
        }
        response = self.client.post('/api/servers/', payload, format='json')
        assert response.status_code == 201
        assert response.data['name'] == 'test-srv'
        assert response.data['status'] == 'unknown'

    def test_create_server_missing_required_fields(self):
        response = self.client.post('/api/servers/', {'name': 'only-name'}, format='json')
        assert response.status_code == 400

    def test_update_server(self):
        srv = ServerModel.objects.create(name='old', host='1.2.3.4', port=22, environment='production')
        response = self.client.patch(f'/api/servers/{srv.id}/', {'name': 'new'}, format='json')
        assert response.status_code == 200
        assert response.data['name'] == 'new'

    def test_delete_server(self):
        srv = ServerModel.objects.create(name='to-delete', host='1.2.3.4', port=22, environment='production')
        response = self.client.delete(f'/api/servers/{srv.id}/')
        assert response.status_code == 204
        assert not ServerModel.objects.filter(pk=srv.id).exists()

    def test_get_nonexistent_server(self):
        from uuid import uuid4
        response = self.client.get(f'/api/servers/{uuid4()}/')
        assert response.status_code == 404

    def test_metrics_summary_returns_shape(self):
        response = self.client.get('/api/metrics/summary/')
        assert response.status_code == 200
        assert 'requests_sent' in response.data
        assert 'exception_count' in response.data

    def test_services_status(self):
        response = self.client.get('/api/metrics/services/')
        assert response.status_code == 200
        assert isinstance(response.data, list)

    def test_log_endpoints_empty(self):
        for path in ['transactions', 'processing', 'application', 'exceptions']:
            r = self.client.get(f'/api/logs/{path}/')
            assert r.status_code == 200
