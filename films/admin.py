from django.contrib import admin
from .models import *


@admin.action(description="Переименовать (добавить слово '(Классика)' к названию)")
def mark_as_classic(modeladmin, request, queryset):
    """Добавляет к названию фильма слово '(Классика)'."""
    for film in queryset:
        if "(Классика)" not in film.name:
            film.name = f"{film.name} (Классика)"
            film.save()


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    list_display = ("name", "author", "genre", "year")
    prepopulated_fields = {"slug": ("name",)}
    actions = [mark_as_classic]
