
from django.http import HttpResponse
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import F, Q  # Q нужен для оператора "ИЛИ" (|), а F для обновления цены
from .models import Product
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Book, Reader

def seed(request):
    Product.objects.create(name="Product 1", description="Description 1", slug="product_1", price=10.99)
    Product.objects.create(name="Product 2", description="Description 2", slug="product_2", price=20.99)
    Product.objects.create(name="Product 3", description="Description 3", slug="product_3", price=30.99)
    Product.objects.create(name="Product 4", description="Description 4", slug="product_4", price=40.99)
    return HttpResponse("Products created successfully")


def get_all_products(request):
    # sort_by = request.GET.get('sort')
    # if sort_by == 'asc':
    #     products = Product.objects.all().order_by('price')
    # elif sort_by == 'desc':
    #     products = Product.objects.all().order_by('-price')
    # else:
    #     products = Product.objects.all()
    # ========================================================

    products = Product.objects.all()

    filter_type = request.GET.get('filter_type')

    if filter_type == 'exact_price':
        products = products.filter(price=20.99)

    elif filter_type == 'price_in':
        products = products.filter(price__in=[10.99, 30.99])

    elif filter_type == 'price_range':
        products = products.filter(price__range=(10.00, 35.00))

    elif filter_type == 'name_exact':
        products = products.filter(name__exact="Product 2")

    elif filter_type == 'name_contains':
        products = products.filter(name__contains="Product")

    elif filter_type == 'name_startswith':
        products = products.filter(name__startswith="Pr")

    elif filter_type == 'name_endswith':
        products = products.filter(name__endswith="t 2")

    elif filter_type == 'and_operator':
        products = products.filter(name__startswith="Pr", price__gt=25)

    elif filter_type == 'or_operator':
        products = products.filter(Q(name__exact="Product 1") | Q(price__gt=40))

    elif filter_type == 'exclude_price':
        products = products.exclude(price=10.99)

    elif filter_type == 'get_by_id':
        try:
            catch = Product.objects.get(id="00000000-0000-0000-0000-000000000000")
        except ObjectDoesNotExist:
            print("Product not found")
            return HttpResponse("Сработал try-except: Продукт не найден в БД! Посмотри в консоль.")

    elif filter_type == 'delete_product':
        try:
            first_prod = Product.objects.first()
            if first_prod:
                Product.objects.get(id=first_prod.id).delete()
        except Exception:
            pass
        products = Product.objects.all()

    elif filter_type == 'update_product':
        first_prod = Product.objects.first()
        if first_prod:
            Product.objects.filter(id=first_prod.id).update(name='Samsung', price=F('price') + 10)
        products = Product.objects.all()

    return render(request, 'products_list.html', {'products': products, 'current_filter': filter_type})


# Завдання 3, 4 та 5: Відображення з перевіркою прав та режимів
@login_required(login_url='/admin/login/')  # Якщо не авторизований - кине на сторінку входу
def books_view(request):
    mode = request.GET.get('mode', 'all')  # За замовчуванням показуємо всі

    if mode == 'available':
        books = Book.objects.filter(is_available=True)  # Тільки в наявності
    else:
        books = Book.objects.all()  # Усі книги

    return render(request, 'books.html', {'books': books, 'mode': mode})


@login_required(login_url='/admin/login/')
def readers_view(request):
    # Завдання 4: Група "Читачі" може переглядати ТІЛЬКИ книги.
    # Тому, якщо користувач в групі "Читачі", ми не пускаємо його на цю сторінку.
    if request.user.groups.filter(name='Читачі').exists():
        return render(request, 'error.html', {'msg': 'У вас немає прав для перегляду списку читачів.'})

    readers = Reader.objects.all()
    return render(request, 'readers.html', {'readers': readers})