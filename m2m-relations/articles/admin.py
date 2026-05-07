from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet

from .models import Article, Tag, Scope


class ScopeInlineFormset(BaseInlineFormSet):
    def clean(self):
        main_tags_count = 0

        for form in self.forms:
            if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                is_main = form.cleaned_data.get('is_main', False)
                if is_main:
                    main_tags_count += 1

        if main_tags_count == 0:
            raise ValidationError(
                'У статьи должен быть ровно один основной раздел (тег). '
                'Выберите один основной тег.'
            )

        if main_tags_count > 1:
            raise ValidationError(
                'Не может быть больше одного основного раздела. '
                'Выберите только один основной тег.'
            )

        return super().clean()


class ScopeInline(admin.TabularInline):
    model = Scope
    formset = ScopeInlineFormset
    extra = 1
    verbose_name = 'Тег статьи'
    verbose_name_plural = 'Теги статьи'


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    inlines = [ScopeInline]
    list_display = ['title', 'published_at']
    list_filter = ['published_at', 'scopes__tag']
    search_fields = ['title', 'text']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']