from django.test import TestCase
from .models import Category,Article

class CategoryModelTest(TestCase):
    def setUp(self):
        self.category=Category.objects.create(name="Sport")

    def test_categoriya_yaratish(self):
        self.assertEqual(self.category.name,"Sport")
        self.assertNotEqual(self.category.name,"Mahalliy")


class ArticleTest(TestCase):
    pass

