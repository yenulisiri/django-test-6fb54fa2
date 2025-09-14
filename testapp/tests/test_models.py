from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo  # ABSOLUTE import

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_todo_creation(self):
        """Test creating a Todo instance."""
        todo = Todo.objects.create(title='My Todo')
        self.assertEqual(todo.title, 'My Todo')
        self.assertFalse(todo.done)  # Default value

    def test_todo_string_representation(self):
        """Test the __str__ method of the Todo model."""
        todo = Todo.objects.create(title='Important Task')
        self.assertEqual(str(todo), 'Important Task')

    def test_todo_title_max_length(self):
        """Test the max_length of the title field."""
        todo = Todo(title='A' * 201)
        with self.assertRaises(ValidationError):
            todo.full_clean()  # Trigger model validation