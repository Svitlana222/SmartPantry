from django.contrib import admin
from .models import Community, CommunityMember, Post, PostImage

admin.site.register(Community)
admin.site.register(CommunityMember)
admin.site.register(Post)
admin.site.register(PostImage)
