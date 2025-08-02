from django.shortcuts import render, redirect
from .models import Tweet, Comment, Like
from .forms import TweetForm, UserRegisterationForm
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.contrib.auth import login
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from uuid import uuid4
from django.conf import settings



def home(request):
    return render(request,'layout.html')

def index(request):
    return render(request,'tweet/index.html')

def tweet_list(request):
    tweets = Tweet.objects.all().order_by('-created_at')
    return render(request,'tweet/tweet_list.html',{
        'tweets':tweets
    })

@login_required
def tweet_create(request):
    if request.method == 'POST':
        form = TweetForm(request.POST, request.FILES)
        if form.is_valid():
            tweet = form.save(commit=False)
            tweet.user = request.user
            tweet.save()
            form.save_m2m()  # In case you have any many-to-many fields
            return redirect('tweet:tweet_list')  # Change if redirecting elsewhere
    else:
        form = TweetForm()
    
    return render(request, 'tweet/tweet_form.html', {'form': form})


@login_required
def tweet_edit(request,tweet_id):
    tweet = get_object_or_404(Tweet,pk=tweet_id,
                               user = request.user)
    if request.method == 'POST':
        form = TweetForm(request.POST,request.FILES,
                         instance=tweet)
        if form.is_valid():
            tweet = form.save(commit= False)
            tweet.user = request.user
            tweet.save()
            return redirect('tweet:tweet_list')
    else:
        form = TweetForm(instance=tweet)
        return render(request,'tweet/tweet_form.html',{
            'form':form
        })

@login_required
def tweet_delete(request,tweet_id):
    tweet = get_object_or_404(Tweet,pk = tweet_id, user = request.user)
    if request.method == 'POST':
        tweet.delete()
        return redirect('tweet:tweet_list')
    
    else:
        return render(request,'tweet/tweet_confirm_delete.html',{
            'tweet':tweet
        })
    

def register(request):
    if request.method == 'POST':
        form = UserRegisterationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            login(request,user)
            return redirect('tweet:tweet_list')
    else:
        form = UserRegisterationForm()
    return render(request, 'registration/register.html',{
        'form':form
    })

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .forms import LoginForm  # Assuming you have the LoginForm from forms.py

def login_view(request):
    # If user is already authenticated, redirect them
    if request.user.is_authenticated:
        return redirect('tweet:tweet_list')
    
    if request.method == 'POST':
        # Use form for validation instead of accessing POST directly
        form = LoginForm(request, data=request.POST)
        
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                
                # Handle "Remember Me" functionality if you have it
                remember_me = form.cleaned_data.get('remember_me', False)
                if not remember_me:
                    # Set session to expire when browser closes
                    request.session.set_expiry(0)
                
                messages.success(request, f"Welcome back, {username}!")
                next_url = request.GET.get('next', 'tweet_list')
                return redirect(next_url)
        
        # If we get here, authentication failed
        messages.error(request, "Invalid username or password.")
        return render(request, 'registration/login.html', {'form': form})
    
    else:
        # GET request - show empty form
        form = LoginForm(request)
    
    return render(request, 'registration/login.html', {'form': form})

def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return render(request, 'registration/logout.html')  # or wherever you want


@login_required  # ADDED: This was missing!
@require_POST
def like_tweet(request, tweet_id):
    try:
        tweet = get_object_or_404(Tweet, id=tweet_id)
        like_exists = Like.objects.filter(user=request.user, tweet=tweet).exists()
        
        if like_exists:
            Like.objects.filter(user=request.user, tweet=tweet).delete()
            liked = False
        else:
            Like.objects.create(user=request.user, tweet=tweet)
            liked = True
        
        return JsonResponse({
            'liked': liked,
            'like_count': tweet.like_count  # Uses the @property from the Tweet model
        })
    except Exception as e:
        # Added error handling for debugging
        return JsonResponse({
            'error': str(e)
        }, status=500)

@login_required  # Added for consistency
def add_comment(request, tweet_id):
    if request.method == 'POST':
        tweet = get_object_or_404(Tweet, id=tweet_id)  # Better error handling
        Comment.objects.create(
            user=request.user,
            tweet=tweet,
            text=request.POST.get('comment_text')
        )
        return redirect('tweet:tweet_detail', tweet_id=tweet_id)
    return redirect('tweet:tweet_detail', tweet_id=tweet_id)  # Handle GET requests


def tweet_detail(request, tweet_id):
    tweet = get_object_or_404(Tweet, id=tweet_id)  # Better error handling
    comments = tweet.comments.all().order_by('-created_at')
    return render(request, 'tweet/tweet_detail.html', {  # Fixed template path
        'tweet': tweet,
        'comments': comments,
    })