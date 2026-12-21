#  Licensed to the Apache Software Foundation (ASF) under one
#  or more contributor license agreements.  See the NOTICE file
#  distributed with this work for additional information
#  regarding copyright ownership.  The ASF licenses this file
#  to you under the Apache License, Version 2.0 (the
#  "License"); you may not use this file except in compliance
#  with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing,
#  software distributed under the License is distributed on an
#  "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
#  KIND, either express or implied.  See the License for the
#  specific language governing permissions and limitations
#  under the License.

from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from .auth import authenticate_client


class UserApiPermissionTest(APITestCase):
    def setUp(self):
        self.plain = authenticate_client(self.client, username="plain-user")
        self.victim = User.objects.create_user(
            username="victim", password="victim-pass"
        )

    def test_non_staff_cannot_list_users(self):
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_non_staff_cannot_grant_staff_or_delete_accounts(self):
        patch = self.client.patch(
            f"/api/users/{self.plain.pk}/",
            {"is_staff": True},
            format="json",
        )
        self.plain.refresh_from_db()
        self.assertEqual(patch.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(self.plain.is_staff)

        delete = self.client.delete(f"/api/users/{self.victim.pk}/")
        self.assertEqual(delete.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(User.objects.filter(pk=self.victim.pk).exists())


class UserApiStaffTest(APITestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username="staff-user",
            password="staff-pass",
            is_staff=True,
        )
        self.client.force_authenticate(user=self.staff)
        self.member = User.objects.create_user(
            username="member", password="member-pass"
        )

    def test_staff_can_list_users(self):
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_staff_cannot_change_is_staff_through_the_api(self):
        response = self.client.patch(
            f"/api/users/{self.member.pk}/",
            {"is_staff": True},
            format="json",
        )
        self.member.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(self.member.is_staff)
