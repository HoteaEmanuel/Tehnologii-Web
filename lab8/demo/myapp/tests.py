from django.test import TestCase
from django.urls import reverse

from .models import Review


class ReviewCrudTests(TestCase):
    def setUp(self):
        self.review = Review.objects.create(email='a@b.com', rating=4, comment='ok')

    def test_home_lists_reviews(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'a@b.com')

    def test_create(self):
        response = self.client.post(reverse('submit_review'), {'email': 'c@d.com', 'rating': 5, 'comment': 'great'})
        self.assertRedirects(response, reverse('home'))
        self.assertEqual(Review.objects.count(), 2)

    def test_create_invalid_rating(self):
        response = self.client.post(reverse('submit_review'), {'email': 'c@d.com', 'rating': 9, 'comment': 'x'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Review.objects.count(), 1)

    def test_update(self):
        url = reverse('update_review', args=[self.review.id])
        self.client.post(url, {'email': 'new@b.com', 'rating': 2, 'comment': 'meh'})
        self.review.refresh_from_db()
        self.assertEqual((self.review.email, self.review.rating), ('new@b.com', 2))

    def test_delete_requires_post(self):
        url = reverse('delete_review', args=[self.review.id])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(Review.objects.count(), 1)
        self.client.post(url)
        self.assertEqual(Review.objects.count(), 0)

    def test_missing_review_404(self):
        self.assertEqual(self.client.get(reverse('update_review', args=[999])).status_code, 404)
