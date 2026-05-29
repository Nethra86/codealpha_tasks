from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import RegisterForm, ProfileForm
from .models import Profile

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)
            login(request, user)
            messages.success(request, "Welcome to SocialHub!")
            return redirect("feed")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})

def user_login(request):
    if request.user.is_authenticated:
        return redirect("feed")
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("feed")
    else:
        form = AuthenticationForm()
    return render(request, "accounts/login.html", {"form": form})

def user_logout(request):
    logout(request)
    return redirect("login")

@login_required
def profile(request, username):
    user = get_object_or_404(User, username=username)
    profile, _ = Profile.objects.get_or_create(user=user)
    is_following = False
    if request.user.is_authenticated and request.user != user:
        my_profile, _ = Profile.objects.get_or_create(user=request.user)
        is_following = profile.followers.filter(id=my_profile.id).exists()
    from posts.models import Post
    posts = Post.objects.filter(author=user).order_by("-created_at")
    return render(request, "accounts/profile.html", {
        "profile_user": user, "profile": profile,
        "posts": posts, "is_following": is_following,
    })

@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated!")
            return redirect("profile", username=request.user.username)
    else:
        form = ProfileForm(instance=profile)
    return render(request, "accounts/edit_profile.html", {"form": form})

@login_required
def follow_toggle(request, username):
    target_user = get_object_or_404(User, username=username)
    my_profile, _ = Profile.objects.get_or_create(user=request.user)
    target_profile, _ = Profile.objects.get_or_create(user=target_user)
    if target_profile.followers.filter(id=my_profile.id).exists():
        target_profile.followers.remove(my_profile)
    else:
        target_profile.followers.add(my_profile)
    return redirect("profile", username=username)
