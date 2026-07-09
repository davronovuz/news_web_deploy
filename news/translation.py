from modeltranslation.translator import register,TranslationOptions
from .models import  Article,Category,Tag



@register(Article)
class ArticleTranslationOptions(TranslationOptions):
    fields=('title','body')


@register(Category)
class ArticleTranslationOptions(TranslationOptions):
    fields=('name',)


@register(Tag)
class ArticleTranslationOptions(TranslationOptions):
    fields=('name',)