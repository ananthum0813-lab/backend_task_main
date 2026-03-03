from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from .serializers import RegisterSerializer, TaskSerializer
from .models import Task, UploadedFile


# 1. Auth Tests

class RegisterSerializerTests(TestCase):

    def test_valid_registration(self):
        data = {
            'username': 'john',
            'email': 'john@example.com',
            'password': 'Test@1234',
            'confirm_password': 'Test@1234',
        }
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_password_mismatch(self):
        data = {
            'username': 'john',
            'email': 'john@example.com',
            'password': 'Test@1234',
            'confirm_password': 'Wrong@1234',
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('confirm_password', serializer.errors)

    def test_password_too_short(self):
        data = {
            'username': 'john',
            'email': 'john@example.com',
            'password': 'Te@1',
            'confirm_password': 'Te@1',
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_password_too_long(self):
        data = {
            'username': 'john',
            'email': 'john@example.com',
            'password': 'Test@12345678901234567',
            'confirm_password': 'Test@12345678901234567',
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_password_missing_number(self):
        data = {
            'username': 'john',
            'email': 'john@example.com',
            'password': 'Test@abcd',
            'confirm_password': 'Test@abcd',
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_password_missing_letter(self):
        data = {
            'username': 'john',
            'email': 'john@example.com',
            'password': '12345@67',
            'confirm_password': '12345@67',
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_password_missing_special_character(self):
        data = {
            'username': 'john',
            'email': 'john@example.com',
            'password': 'Test1234',
            'confirm_password': 'Test1234',
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_confirm_password_not_saved_to_db(self):
        data = {
            'username': 'john',
            'email': 'john@example.com',
            'password': 'Test@1234',
            'confirm_password': 'Test@1234',
        }
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        # Should never be stored in the database
        self.assertFalse(hasattr(user, 'confirm_password'))

    def test_password_is_hashed_after_save(self):
        data = {
            'username': 'john',
            'email': 'john@example.com',
            'password': 'Test@1234',
            'confirm_password': 'Test@1234',
        }
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        # Never store plain text passwords
        self.assertNotEqual(user.password, 'Test@1234')


# 2. Task Tests

class TaskSerializerTests(TestCase):

    def test_valid_task(self):
        data = {
            'title': 'Buy groceries',
            'description': 'Milk, eggs, bread',
            'completed': False,
        }
        serializer = TaskSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_task_without_title(self):
        data = {
            'description': 'No title here',
            'completed': False,
        }
        serializer = TaskSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_task_default_completed_is_false(self):
        data = {'title': 'New Task'}
        serializer = TaskSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertFalse(serializer.validated_data.get('completed', False))

    def test_task_description_is_optional(self):
        data = {'title': 'Task without description'}
        serializer = TaskSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_task_read_only_fields(self):
        serializer = TaskSerializer()
        self.assertIn('id', serializer.Meta.read_only_fields)
        self.assertIn('created_at', serializer.Meta.read_only_fields)


class TaskModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='john', password='Test@1234')

    def test_task_created_successfully(self):
        task = Task.objects.create(
            user=self.user,
            title='Test Task',
            description='Test Description',
        )
        self.assertEqual(task.title, 'Test Task')
        self.assertEqual(task.user, self.user)

    def test_task_default_completed_false(self):
        task = Task.objects.create(user=self.user, title='Test Task')
        self.assertFalse(task.completed)

    def test_task_str_returns_title(self):
        task = Task.objects.create(user=self.user, title='My Task')
        self.assertEqual(str(task), 'My Task')

    def test_task_deleted_when_user_deleted(self):
        Task.objects.create(user=self.user, title='Task 1')
        self.user.delete()
        self.assertEqual(Task.objects.count(), 0)


# 3. File Management Tests

class UploadedFileModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='john', password='Test@1234')

    def test_file_created_successfully(self):
        file = SimpleUploadedFile('test.txt', b'Hello World', content_type='text/plain')
        uploaded = UploadedFile.objects.create(
            user=self.user,
            file=file,
            original_name='test.txt',
            file_size=file.size,
        )
        self.assertEqual(uploaded.original_name, 'test.txt')
        self.assertEqual(uploaded.user, self.user)

    def test_file_size_saved_correctly(self):
        file = SimpleUploadedFile('test.txt', b'Hello World', content_type='text/plain')
        uploaded = UploadedFile.objects.create(
            user=self.user,
            file=file,
            original_name='test.txt',
            file_size=file.size,
        )
        self.assertEqual(uploaded.file_size, file.size)

    def test_file_str_returns_original_name(self):
        file = SimpleUploadedFile('test.txt', b'Hello', content_type='text/plain')
        uploaded = UploadedFile.objects.create(
            user=self.user,
            file=file,
            original_name='test.txt',
            file_size=file.size,
        )
        self.assertEqual(str(uploaded), 'test.txt')

    def test_file_deleted_when_user_deleted(self):
        file = SimpleUploadedFile('test.txt', b'Hello', content_type='text/plain')
        UploadedFile.objects.create(
            user=self.user,
            file=file,
            original_name='test.txt',
            file_size=file.size,
        )
        self.user.delete()
        self.assertEqual(UploadedFile.objects.count(), 0)

    def test_multiple_files_per_user(self):
        for i in range(3):
            file = SimpleUploadedFile(f'test{i}.txt', b'Hello', content_type='text/plain')
            UploadedFile.objects.create(
                user=self.user,
                file=file,
                original_name=f'test{i}.txt',
                file_size=file.size,
            )
        self.assertEqual(UploadedFile.objects.filter(user=self.user).count(), 3)