from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .models import Student


class StudentAdminPermissionsTests(TestCase):
    def setUp(self):
        self.staff_user = get_user_model().objects.create_user(
            username="records_staff",
            password="test-password",
            is_staff=True,
        )
        permissions = Permission.objects.filter(
            content_type__app_label="registration",
            codename__in=("view_student", "add_student", "change_student"),
        )
        self.staff_user.user_permissions.set(permissions)
        self.student = Student.objects.create(
            student_name="Test Student",
            program="Testing",
            year_level=1,
            email="student@example.com",
        )
        self.client.force_login(self.staff_user)

    def test_staff_can_view_and_change_student_but_not_delete(self):
        changelist = self.client.get(reverse("admin:registration_student_changelist"))
        self.assertEqual(changelist.status_code, 200)
        self.assertContains(changelist, self.student.student_name)

        change_page = self.client.get(
            reverse(
                "admin:registration_student_change",
                args=(self.student.pk,),
            )
        )
        self.assertEqual(change_page.status_code, 200)

        delete_page = self.client.get(
            reverse(
                "admin:registration_student_delete",
                args=(self.student.pk,),
            )
        )
        self.assertEqual(delete_page.status_code, 403)
