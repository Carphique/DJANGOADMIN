from django.contrib import admin
from .models import Product, Project, Task
from .models import Book, Reader

admin.site.register(Book)
admin.site.register(Reader)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # Колонки у загальному списку товарів
    list_display = (
        'name',
        'price',
        'discount_price',
        'display_final_price',
        'stock',
        'is_active',
        'created_at'
    )
    list_display_links = ("name",)
    list_filter = ('is_active', 'created_at', 'updated_at')
    search_fields = ("id", 'name', 'description')
    prepopulated_fields = {'slug': ('name',)}

    # Базові набори полів для Суперюзера та Контент-менеджера
    fieldsets = (
        ('General info', {
            'fields': ('name', 'slug', 'description', 'image_path')
        }),
        ("Finance", {
            'fields': ('price', 'discount_price', 'stock')
        }),
        ("Status", {
            'fields': ('is_active',)
        }),
    )

    @admin.display(description="Final price")
    def display_final_price(self, obj):
        return obj.get_final_price()

    # --- ДИНАМІЧНЕ НАЛАШТУВАННЯ ПРАВ ДОСТУПУ ДО ПОЛІВ ---

    def get_fieldsets(self, request, obj=None):
        """Визначає, які блоки полів бачить користувач всередині товару"""
        # Якщо користувач суперюзер або контент-менеджер — показуємо все
        if request.user.is_superuser or request.user.groups.filter(name='Content Managers').exists():
            return self.fieldsets

        # Для Маркетолога показуємо загальну інфу та фінанси (без статусу)
        if request.user.groups.filter(name='Marketers').exists():
            return (
                ('General info', {'fields': ('name', 'slug', 'description', 'image_path')}),
                ('Finance', {'fields': ('price', 'discount_price')}),  # Без поля stock
            )

        # Для Комірника ховаємо фінанси повністю! Залишаємо тільки назву, склад та статус
        if request.user.groups.filter(name='Storekeepers').exists():
            return (
                ('General info', {'fields': ('name', 'description')}),
                ('Stock Management', {'fields': ('stock',)}),
                ('Status', {'fields': ('is_active',)}),
            )

        return self.fieldsets

    def get_readonly_fields(self, request, obj=None):
        """Визначає, які поля користувач може лише переглядати, але не редагувати"""
        readonly_fields = super().get_readonly_fields(request, obj)

        # Суперюзер може редагувати все
        if request.user.is_superuser:
            return readonly_fields

        # 1. Контент-менеджер: може редагувати все, що дозволено базово
        if request.user.groups.filter(name='Content Managers').exists():
            return readonly_fields

        # 2. Маркетолог: може змінювати ТІЛЬКИ ціну та дисконт. Решта полів — Read Only.
        if request.user.groups.filter(name='Marketers').exists():
            return ('name', 'slug', 'description', 'image_path')

        # 3. Комірник: може змінювати ТІЛЬКИ stock та is_active.
        if request.user.groups.filter(name='Storekeepers').exists():
            return ('name', 'description')

        return readonly_fields

    def has_delete_permission(self, request, obj=None):
        """Заборона видалення для Контент-менеджерів, Маркетологів та Комірників"""
        if request.user.is_superuser:
            return True
        # Якщо користувач у будь-якій з цих груп — кнопка "Видалити" зникне
        if request.user.groups.filter(name__in=['Content Managers', 'Marketers', 'Storekeepers']).exists():
            return False
        return super().has_delete_permission(request, obj)


# --- НАЛАШТУВАННЯ ДЛЯ PROJECT ТА TASK ---

class TaskInline(admin.TabularInline):
    model = Task
    extra = 1
    fields = ('name', 'description')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')
    search_fields = ('name', 'description')
    list_filter = ('created_at', 'updated_at')
    inlines = [TaskInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('name', 'members', 'created_at', 'updated_at')
    search_fields = ('name', 'description')
    list_filter = ('members', 'created_at', 'updated_at')