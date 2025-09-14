from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo # ABSOLUTE import
from testapp.serializers import TodoSerializer  # ABSOLUTE import

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_todo_serializer_valid_data(self):
        """Test serializing a valid Todo object."""
        todo_data = {'title': 'Valid Todo', 'done': True}
        serializer = TodoSerializer(data=todo_data)
        self.assertTrue(serializer.is_valid())
        todo = serializer.save()
        self.assertEqual(todo.title, 'Valid Todo')
        self.assertTrue(todo.done)

    def test_todo_serializer_invalid_data_empty_title(self):
        """Test serializing a Todo object with an empty title."""
        todo_data = {'title': '', 'done': False}
        serializer = TodoSerializer(data=todo_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)
        self.assertEqual(serializer.errors['title'][0], 'Title cannot be empty or whitespace-only.')

    def test_todo_serializer_invalid_data_whitespace_title(self):
        """Test serializing a Todo object with a whitespace-only title."""
        todo_data = {'title': '   ', 'done': False}
        serializer = TodoSerializer(data=todo_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)
        self.assertEqual(serializer.errors['title'][0], 'Title cannot be empty or whitespace-only.')

    def test_todo_serializer_valid_data_special_characters(self):
        """Test serializing a Todo object with title containing special characters."""
        todo_data = {'title': '!@#$%^&*()', 'done': True}
        serializer = TodoSerializer(data=todo_data)
        self.assertTrue(serializer.is_valid())
        todo = serializer.save()
        self.assertEqual(todo.title, '!@#$%^&*()')
        self.assertTrue(todo.done)

    def test_todo_serializer_update(self):
        """Test updating a Todo object using the serializer."""
        todo = Todo.objects.create(title='Initial Title', done=False)
        new_data = {'title': 'Updated Title', 'done': True}
        serializer = TodoSerializer(todo, data=new_data)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        todo.refresh_from_db() # Reload from database
        self.assertEqual(todo.title, 'Updated Title')
        self.assertTrue(todo.done)