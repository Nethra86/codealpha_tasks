from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.contrib import messages
from accounts.models import Profile
from .models import Post, Comment
from .forms import PostForm, CommentForm

@login_required
def feed(request):
    my_profile, _ = Profile.objects.get_or_create(user=request.user)
    following_profiles = my_profile.following.all()
    following_users = User.objects.filter(profile__in=following_profiles)
    posts = Post.objects.filter(author__in=list(following_users) + [request.user])
    form = PostForm()
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Post created!")
            return redirect("feed")
    return render(request, "posts/feed.html", {"posts": posts, "form": form})

@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comment_form = CommentForm()
    if request.method == "POST":
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            c = comment_form.save(commit=False)
            c.post = post
            c.author = request.user
            c.save()
            return redirect("post_detail", pk=pk)
    return render(request, "posts/post_detail.html", {"post": post, "comment_form": comment_form})

@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"liked": liked, "count": post.likes_count()})
    return redirect(request.META.get("HTTP_REFERER", "feed"))

@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.info(request, "Post deleted.")
    return redirect("feed")

def explore(request):
    posts = Post.objects.all()
    return render(request, "posts/explore.html", {"posts": posts})
