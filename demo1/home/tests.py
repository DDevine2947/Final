from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Order

# Create your tests here.

class Tests(TestCase):
    def test_admin_can_access_analytics(self):
        admin = User.objects.create_user(
            username='admin',
            password='test12345',
            is_staff=True
        )
        self.client.login(username='admin', password='test12345')
        response = self.client.get(reverse('home:analytics'))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse('home:analytics_data'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')
        data = response.json()
        self.assertIn('total_orders', data)
        self.assertIn('total_revenue', data)
        self.assertIn('top_products', data)

    def test_regular_user_cannot_access_analytics(self):
        user = User.objects.create_user(
            username='regular',
            password='test12345',
            is_staff =False
        )
        self.client.login(username='regular', password='test12345')
        response = self.client.get(reverse('home:analytics'))
        self.assertEqual(response.status_code, 302)

    def test_user_can_only_see_their_own_orders(self):
        user1 = User.objects.create_user(
            username='user1',
            password='test12345'
        )
        user2 = User.objects.create_user(
            username='user2',
            password='test12345'
        )

        order1 = Order.objects.create(
            user=user1,
            total=25.00
        )

        order2 = Order.objects.create(
            user=user2,
            total=50.00
        )

        self.client.login(username='user1', password='test12345')
        response = self.client.get(reverse('home:order_history'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['orders']), [order1])

    def test_signup_rejects_passwords_that_do_not_match(self):
        response = self.client.post(reverse('home:signUp'), {
            'username': 'newuser',
            'first_name': 'new',
            'last_name': 'user',
            'email': 'newuser@gmail.com',
            'password': 'password123',
            'confirm_password': 'different123'
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newuser').exists())

    def test_analytics_calculates_order_totals(self):
        user = User.objects.create_user(
            username='customer',
            password='test12345',
        )

        admin = User.objects.create_user(
            username='admin3',
            password='test12345',
            is_staff=True
        )

        Order.objects.create(
            user=user,
            total=25.00,
            completed=True
        )

        Order.objects.create(
            user=user,
            total=50.00,
            completed=True
        )

        self.client.login(username='admin3', password='test12345')

        response = self.client.get(reverse('home:analytics_data'))
        data = response.json()
        self.assertEqual(data['total_orders'], 2)
        self.assertEqual(data['total_revenue'], 75.0)