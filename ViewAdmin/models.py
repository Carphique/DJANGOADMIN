from email.policy import default
from wsgiref.validate import validator

from django.db import models
import uuid
from django.core.validators import MinValueValidator
from django.contrib.auth.models import User
from django.db.models import Avg
from django.utils.text import slugify
from django.conf import settings

class Product(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    description = models.TextField(null=False, verbose_name="Product Description")

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.001)]
    )

    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.00)],
        null=True,
        blank=True,
        verbose_name='Discount Price'
    )

    is_active = models.BooleanField(default=True)
    image_path = models.CharField(max_length=255, null=True)
    stock=models.IntegerField(validators=[MinValueValidator(0)], default=0, verbose_name="Stok Quantity")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_final_price(self):
        if self.discount_price is not None and self.discount_price < self.price:
            return self.discount_price
        return self.price

    class Meta:
        db_table = 'dj_product'
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    def __str__(self):
        return f"""
        ''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
        ProductId: {self.id}
        Name: {self.name}
        Price: {self.price}
        Description:{self.description}
        ''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
        """

class Project(models.Model):
    id = models.UUIDField(
        primary_key = True,
        default = uuid.uuid4,
        editable = False
    )

    name = models.CharField(
        max_length = 255
    )

    description = models.TextField()
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="projects"

    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dj_project'


class Task(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=225)
    description = models.TextField()
    members = models.ForeignKey(
        Project,
        related_name = 'tasks',
        on_delete = models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dj_tasks'


from django.db import models


# Завдання 1 та 2: Моделі та зв'язки
class Book(models.Model):
    title = models.CharField(max_length=200, verbose_name="Назва книги")
    author = models.CharField(max_length=200, verbose_name="Автор")
    year = models.IntegerField(verbose_name="Рік видання")
    style = models.CharField(max_length=100, verbose_name="Стиль (Жанр)")
    publisher = models.CharField(max_length=200, verbose_name="Видавництво")
    is_available = models.BooleanField(default=True, verbose_name="В наявності")

    def __str__(self):
        return self.title


class Reader(models.Model):
    first_name = models.CharField(max_length=100, verbose_name="Ім'я")
    last_name = models.CharField(max_length=100, verbose_name="Прізвище")
    phone = models.CharField(max_length=20, verbose_name="Контактний телефон")
    email = models.EmailField(verbose_name="Email")
    date_registered = models.DateField(auto_now_add=True, verbose_name="Дата запису")

    borrowed_books = models.ManyToManyField(Book, blank=True, related_name="readers", verbose_name="Взяті книги")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"