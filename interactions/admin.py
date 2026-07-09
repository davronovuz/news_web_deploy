from django.contrib import admin
from .models import Comment,Like


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display        = ('article', 'author')
    search_fields       = ('article', 'author')



@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display        = ('article','user')



