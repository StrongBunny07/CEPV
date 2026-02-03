"""
Tests for per-user dataset limits and filtering
"""
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from equipment.models import Dataset, Equipment
from equipment.utils import maintain_dataset_limit
import io


class DatasetUserIsolationTest(TestCase):
    """Test that users can only see their own datasets"""
    
    def setUp(self):
        """Set up test users and client"""
        self.client = APIClient()
        
        # Create test users
        self.user1 = User.objects.create_user(username='user1', password='pass1')
        self.user2 = User.objects.create_user(username='user2', password='pass2')
        
    def test_users_see_only_their_datasets(self):
        """Test that users can only see datasets they uploaded"""
        # Create datasets for user1
        Dataset.objects.create(
            name='User1 Dataset 1',
            uploaded_by=self.user1,
            file_path='file1.csv',
            total_count=10
        )
        Dataset.objects.create(
            name='User1 Dataset 2',
            uploaded_by=self.user1,
            file_path='file2.csv',
            total_count=20
        )
        
        # Create datasets for user2
        Dataset.objects.create(
            name='User2 Dataset 1',
            uploaded_by=self.user2,
            file_path='file3.csv',
            total_count=30
        )
        
        # Login as user1
        self.client.force_authenticate(user=self.user1)
        response = self.client.get('/api/datasets/')
        
        # User1 should see only their 2 datasets
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        for dataset in response.data:
            self.assertEqual(dataset['uploaded_by']['username'], 'user1')
        
        # Login as user2
        self.client.force_authenticate(user=self.user2)
        response = self.client.get('/api/datasets/')
        
        # User2 should see only their 1 dataset
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['uploaded_by']['username'], 'user2')


class DatasetLimitTest(TestCase):
    """Test that dataset limit of 5 is enforced per user"""
    
    def setUp(self):
        """Set up test users"""
        self.user1 = User.objects.create_user(username='user1', password='pass1')
        self.user2 = User.objects.create_user(username='user2', password='pass2')
    
    def test_maintain_dataset_limit_per_user(self):
        """Test that maintain_dataset_limit only affects the specified user"""
        # Create 6 datasets for user1
        for i in range(6):
            Dataset.objects.create(
                name=f'User1 Dataset {i+1}',
                uploaded_by=self.user1,
                file_path=f'file{i+1}.csv',
                total_count=10 * (i+1)
            )
        
        # Create 3 datasets for user2
        for i in range(3):
            Dataset.objects.create(
                name=f'User2 Dataset {i+1}',
                uploaded_by=self.user2,
                file_path=f'user2_file{i+1}.csv',
                total_count=20 * (i+1)
            )
        
        # Apply limit for user1
        maintain_dataset_limit(self.user1, limit=5)
        
        # User1 should have exactly 5 datasets (oldest deleted)
        user1_datasets = Dataset.objects.filter(uploaded_by=self.user1)
        self.assertEqual(user1_datasets.count(), 5)
        
        # User2 should still have all 3 datasets
        user2_datasets = Dataset.objects.filter(uploaded_by=self.user2)
        self.assertEqual(user2_datasets.count(), 3)
        
        # Verify that the oldest dataset for user1 was deleted
        remaining_names = [d.name for d in user1_datasets]
        self.assertNotIn('User1 Dataset 1', remaining_names)
        self.assertIn('User1 Dataset 6', remaining_names)
    
    def test_automatic_limit_on_upload(self):
        """Test that uploading a 6th dataset automatically removes the oldest"""
        # Create 5 datasets
        for i in range(5):
            Dataset.objects.create(
                name=f'Dataset {i+1}',
                uploaded_by=self.user1,
                file_path=f'file{i+1}.csv',
                total_count=10
            )
        
        self.assertEqual(Dataset.objects.filter(uploaded_by=self.user1).count(), 5)
        
        # Create 6th dataset which should trigger limit
        Dataset.objects.create(
            name='Dataset 6',
            uploaded_by=self.user1,
            file_path='file6.csv',
            total_count=10
        )
        
        # Manually call maintain_dataset_limit (normally called in save_dataset_to_db)
        maintain_dataset_limit(self.user1)
        
        # Should still have only 5 datasets
        user_datasets = Dataset.objects.filter(uploaded_by=self.user1)
        self.assertEqual(user_datasets.count(), 5)
        
        # The oldest (Dataset 1) should be deleted
        remaining_names = [d.name for d in user_datasets]
        self.assertNotIn('Dataset 1', remaining_names)
        self.assertIn('Dataset 6', remaining_names)


class AuthenticationRequiredTest(TestCase):
    """Test that authentication is required for dataset operations"""
    
    def setUp(self):
        """Set up test client"""
        self.client = APIClient()
        self.user = User.objects.create_user(username='testuser', password='testpass')
    
    def test_unauthenticated_cannot_list_datasets(self):
        """Test that unauthenticated users cannot list datasets"""
        response = self.client.get('/api/datasets/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_unauthenticated_cannot_upload_dataset(self):
        """Test that unauthenticated users cannot upload datasets"""
        csv_content = "Equipment Name,Type,Flowrate,Pressure,Temperature\nPump1,Pump,100,50,25"
        csv_file = io.BytesIO(csv_content.encode('utf-8'))
        csv_file.name = 'test.csv'
        
        response = self.client.post('/api/datasets/upload/', {'file': csv_file}, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_authenticated_can_access_datasets(self):
        """Test that authenticated users can access datasets"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/datasets/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)


if __name__ == '__main__':
    import django
    django.setup()
    from django.test.utils import get_runner
    from django.conf import settings
    TestRunner = get_runner(settings)
    test_runner = TestRunner()
    failures = test_runner.run_tests(["equipment.tests"])
