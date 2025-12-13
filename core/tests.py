from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status


class HealthCheckTestCase(TestCase):
    """Test the health check endpoint"""
    
    def setUp(self):
        self.client = APIClient()
    
    def test_health_check(self):
        """Test that health check returns 200"""
        response = self.client.get('/api/health/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('status', response.data)
        self.assertEqual(response.data['status'], 'healthy')


class DeviceControlTestCase(TestCase):
    """Test device control endpoints"""
    
    def setUp(self):
        self.client = APIClient()
    
    def test_device_control_missing_data(self):
        """Test device control with missing data"""
        response = self.client.post('/api/device-control/', {})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class EnergyReadingsTestCase(TestCase):
    """Test energy readings endpoint"""
    
    def setUp(self):
        self.client = APIClient()
    
    def test_get_energy_readings(self):
        """Test getting energy readings"""
        response = self.client.get('/api/energy-readings/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('readings', response.data)