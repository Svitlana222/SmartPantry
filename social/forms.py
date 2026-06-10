from django import forms
from .models import Community, Post, PostImage

class CommunityForm(forms.ModelForm):
    class Meta:
        model = Community
        fields = ["name", "description"]

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["content"]

class PostImageForm(forms.ModelForm):
    class Meta:
        model = PostImage
        fields = ["image"]
