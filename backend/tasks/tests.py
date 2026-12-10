from rest_framework.test import APITestCase
from rest_framework import status
from django.test import TestCase
from django.urls import reverse
from .models import Task


class TaskApiTests(APITestCase):
    def setUp(self):
        self.task = Task.objects.create(
            title='Prepare report',
            start_date='2026-12-01',
            end_date='2026-12-10',
        )

    def test_completing_task_persists_completion_status(self):
        response = self.client.patch(
            f'/api/tasks/{self.task.id}/',
            {'is_completed': True},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_completed'])
        self.task.refresh_from_db()
        self.assertTrue(self.task.is_completed)

    def test_modify_task_updates_its_fields(self):
        response = self.client.patch(
            f'/api/tasks/{self.task.id}/',
            {'title': 'Updated report'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Updated report')


class TaskPageTests(TestCase):
    def setUp(self):
        self.task = Task.objects.create(
            title='Prepare report',
            start_date='2026-12-01',
            end_date='2026-12-10',
        )

    def test_create_task_from_dashboard(self):
        response = self.client.post(reverse('home'), {
            'title': 'Plan launch',
            'start_date': '2026-12-11',
            'end_date': '2026-12-12',
        })

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(Task.objects.filter(title='Plan launch').exists())

    def test_update_task_from_dashboard(self):
        response = self.client.post(
            reverse('task_edit', args=[self.task.pk]),
            {
                'title': 'Updated report',
                'start_date': '2026-12-01',
                'end_date': '2026-12-10',
            },
        )

        self.assertRedirects(response, reverse('home'))
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Updated report')

    def test_invalid_date_order_is_rejected(self):
        response = self.client.post(reverse('home'), {
            'title': 'Invalid task',
            'start_date': '2026-12-12',
            'end_date': '2026-12-11',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Task.objects.filter(title='Invalid task').exists())
        self.assertContains(response, 'End date cannot be before start date.')

    def test_toggle_and_delete_task(self):
        toggle_response = self.client.post(
            reverse('task_toggle', args=[self.task.pk]),
        )
        self.assertRedirects(toggle_response, reverse('home'))
        self.task.refresh_from_db()
        self.assertTrue(self.task.is_completed)

        delete_url = reverse('task_delete', args=[self.task.pk])
        confirm_response = self.client.get(delete_url)
        self.assertEqual(confirm_response.status_code, 200)
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

        delete_response = self.client.post(delete_url)
        self.assertRedirects(delete_response, reverse('home'))
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_dashboard_filter_keeps_all_task_counts(self):
        Task.objects.create(
            title='Completed task',
            start_date='2026-12-01',
            end_date='2026-12-10',
            is_completed=True,
        )

        response = self.client.get(reverse('home'), {'status': 'pending'})

        self.assertEqual(response.context['total_count'], 2)
        self.assertEqual(response.context['pending_count'], 1)
        self.assertEqual(response.context['completed_count'], 1)
        self.assertEqual(list(response.context['tasks']), [self.task])
