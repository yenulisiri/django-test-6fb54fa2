from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Todo  # ABSOLUTE import
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.todo1 = Todo.objects.create(title='Grocery Shopping')
        self.todo2 = Todo.objects.create(title='Pay Bills', done=True)

    def test_todo_list_get(self):
        """Test GET request to /todos/ endpoint."""
        url = reverse('todo-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_todo_list_post_valid_data(self):
        """Test POST request to /todos/ endpoint with valid data."""
        url = reverse('todo-list')
        data = {'title': 'New Todo'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 3)  # Verify a new todo was created
        self.assertEqual(Todo.objects.last().title, 'New Todo')

    def test_todo_list_post_invalid_data_empty_title(self):
        """Test POST request to /todos/ endpoint with invalid data (empty title)."""
        url = reverse('todo-list')
        data = {'title': ''}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 2)  # Verify no new todo was created
        self.assertEqual(response.data['title'][0], 'Title cannot be empty or whitespace-only.')

    def test_todo_list_post_invalid_data_missing_title(self):
        """Test POST request to /todos/ endpoint with invalid data (missing title)."""
        url = reverse('todo-list')
        data = {}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)

    def test_todo_detail_get_existing_todo(self):
        """Test GET request to /todos/<pk>/ endpoint for an existing todo."""
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Grocery Shopping')

    def test_todo_detail_get_non_existing_todo(self):
        """Test GET request to /todos/<pk>/ endpoint for a non-existing todo."""
        url = reverse('todo-detail', kwargs={'pk': 999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_todo_detail_put_existing_todo(self):
        """Test PUT request to /todos/<pk>/ endpoint for an existing todo."""
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        data = {'title': 'Updated Grocery Shopping', 'done': True}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertEqual(self.todo1.title, 'Updated Grocery Shopping')
        self.assertTrue(self.todo1.done)

    def test_todo_detail_put_non_existing_todo(self):
        """Test PUT request to /todos/<pk>/ endpoint for a non-existing todo."""
        url = reverse('todo-detail', kwargs={'pk': 999})
        data = {'title': 'Updated Grocery Shopping', 'done': True}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_todo_detail_delete_existing_todo(self):
        """Test DELETE request to /todos/<pk>/ endpoint for an existing todo."""
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Todo.objects.count(), 1) #Verify was deleted

    def test_todo_detail_delete_non_existing_todo(self):
        """Test DELETE request to /todos/<pk>/ endpoint for a non-existing todo."""
        url = reverse('todo-detail', kwargs={'pk': 999})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)