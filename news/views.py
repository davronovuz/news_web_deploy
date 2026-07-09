from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import TemplateView

from .models import Article
from django.db.models import Q
from interactions.models import Comment
from django.core.paginator import Paginator

def home_page(request):
    latest_new=Article.published.all()[0]
    latest_new2=Article.published.all()[1:5]


    query=request.GET.get('q','')
    if query:
        articles=Article.published.filter(
            Q(title__icontains=query)|Q(body__icontains=query)
        )
        return  render(request,"search.html",{ "articles":articles })



    context={
        "latest_new":latest_new,
        "latest_new2":latest_new2
    }


    return render(request,"index.html",context)



def detail_page(request,slug):
    article=get_object_or_404(Article.published,slug=slug)
    comments=Comment.objects.filter(article=article,parent__isnull=True)

    #Ko'rilgan yangiluiklar ro'yxatini sessiondan olamiz
    viewed=request.session.get('viewed_articles',[])
    if article.id not in viewed:
        article.views_count+=1
        article.save()
        viewed.append(article.id)
        request.session['viewed_articles']=viewed

    if request.method=='POST' and request.user.is_authenticated:
        body=request.POST.get('body')
        parent_id=request.POST.get('parent_id')
        if body:
            Comment.objects.create(
                article=article,
                body=body,
                author=request.user,
                parent_id=parent_id
            )
            return redirect('detail',slug=slug)

    context={
        "article":article,
        "comments":comments
    }
    return render(request,"single-page.html",context)

def sport_page(request):
    sport_news=Article.published.filter(category__name="Sport")
    return render(request,"sport.html",{"sport_news":sport_news})


# function view
# def contact_page(request):
#     return  render(request,"contact.html")

#class view
class ContactPage(TemplateView):
    template_name = 'contact.html'


def sport_news_page(request):
    articles=Article.published.filter(category__name='Sport')
    paginator=Paginator(articles,4)
    page_number=request.GET.get('page')

    page_obj=paginator.get_page(page_number)

    context={
        "page_obj":page_obj
    }
    return render(request,"sports.html",context)







