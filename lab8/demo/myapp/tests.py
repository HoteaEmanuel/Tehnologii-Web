import io
import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Post, Review

TEMP_MEDIA = tempfile.mkdtemp()


def make_image():
    buf = io.BytesIO()
    Image.new('RGB', (4, 4), 'blue').save(buf, 'PNG')
    return SimpleUploadedFile('t.png', buf.getvalue(), content_type='image/png')


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class PostTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.post = Post.objects.create(
            title='Primul post', post_date='2026-12-01', image=make_image(),
            paragraph='Rezumat', more_details_for_the_dedicated_page='Detalii extinse')

    def test_home_lists_posts_with_detail_link(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Primul post')
        self.assertContains(response, reverse('post_detail', args=[self.post.id]))

    def test_post_detail_shows_extra_details(self):
        response = self.client.get(reverse('post_detail', args=[self.post.id]))
        self.assertContains(response, 'Rezumat')
        self.assertContains(response, 'Detalii extinse')

    def test_post_detail_404(self):
        self.assertEqual(self.client.get(reverse('post_detail', args=[999])).status_code, 404)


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
