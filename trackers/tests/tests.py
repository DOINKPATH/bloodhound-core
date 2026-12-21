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
from django.test import TestCase
from django.urls import resolve, reverse


class HomePageTest(TestCase):
    def test_root_url_resolves_to_home_page_view(self):
        found = resolve("/")
        self.assertEqual(found.url_name, "home")

    def test_home_page_redirects_anonymous_users_to_login(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_authenticated_home_page_returns_expected_html(self):
        User.objects.create_user(username="tracker", password="tracker-pass")
        self.client.login(username="tracker", password="tracker-pass")
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<title>Bloodhound Trackers</title>")
        self.assertContains(response, "Signed in as tracker.")

    def test_login_page_renders(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sign in to Bloodhound")

    def test_login_form_preserves_next_redirect(self):
        User.objects.create_user(username="tracker", password="tracker-pass")
        login_page = self.client.get("/accounts/login/?next=/admin/")
        self.assertContains(login_page, 'name="next"')
        self.assertContains(login_page, 'value="/admin/"')

        response = self.client.post(
            "/accounts/login/",
            {
                "username": "tracker",
                "password": "tracker-pass",
                "next": "/admin/",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/admin/")
