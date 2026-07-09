from django.contrib.auth.decorators import login_required
from django.shortcuts import render,get_object_or_404
from django.views.generic import ListView

from .models import Profile

def profile_page(request,pk):
   user=get_object_or_404(Profile,id=pk)
   context={
       "user":user
   }
   return render(request,"profile.html",context)


class ProfileList(ListView):
    model = Profile
    template_name = "profile.html"
    context_object_name = "user"



