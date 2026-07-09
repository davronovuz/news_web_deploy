from django.shortcuts import redirect,get_object_or_404
from django.views import  View
from news.models import Article
from .models import Like



class LikeArticle(View):
    def post(self,request,slug):
        article=get_object_or_404(Article,slug=slug)
        like,created=Like.objects.get_or_create(article=article,user=request.user)

        if not created:
            like.delete()
        return redirect('detail',slug=slug)

