from rest_framework import serializers
from .models import Post, Comment, PostLike

class PostSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    nickname = serializers.CharField(source='user.nickname', read_only=True)

    class Meta:
        model = Post
        fields = ['id', 'title', 'content', 'image', 'created_at', 'user', 'nickname']
        read_only_fields = ['id', 'created_at', 'user']


class CommentSerializer(serializers.ModelSerializer):
    post_title = serializers.CharField(source='post.title', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    profile_image_url = serializers.SerializerMethodField()  # ✅ 추가
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    nickname = serializers.CharField(source='user.nickname', read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'user_id', 'content', 'post_title', 'created_at', 'username', 'nickname', 'profile_image_url']

    def get_profile_image_url(self, obj):
        request = self.context.get('request', None)
        user = getattr(obj, 'user', None)

        if user and user.profile_image:
            try:
                if request:
                    return request.build_absolute_uri(user.profile_image.url)
                else:
                    return user.profile_image.url  # fallback (상대 경로 반환)
            except ValueError:
                pass
        return None







class PostListSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username')
    user_id = serializers.IntegerField(source='user.id', read_only=True)  # ✅ 요거 추가
    profile_image_url = serializers.SerializerMethodField()
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    like_count = serializers.IntegerField(source='likes.count', read_only=True)
    view_count = serializers.IntegerField(default=0)
    image = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    nickname = serializers.CharField(source='user.nickname', read_only=True)

    class Meta:
        model = Post
        fields = [
            'id', 'title', 'content', 'username', 'user_id', 'nickname',
            'profile_image_url', 'created_at', 'image',
            'like_count', 'comment_count', 'view_count', 'is_liked'
        ]

    def get_profile_image_url(self, obj):
        request = self.context.get('request', None)
        user = getattr(obj, 'user', None)

        if user and user.profile_image:
            try:
                if request:
                    return request.build_absolute_uri(user.profile_image.url)
                else:
                    return user.profile_image.url
            except ValueError:
                pass
        return None

    def get_image(self, obj):
        request = self.context.get('request')
        if obj.image and hasattr(obj.image, 'url'):
            return request.build_absolute_uri(obj.image.url)
        return None


    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            return PostLike.objects.filter(user=request.user, post=obj).exists()
        return False

    def get_image(self, obj):
        request = self.context.get('request')
        if obj.image and hasattr(obj.image, 'url'):
            return request.build_absolute_uri(obj.image.url)
        return None


class PostDetailSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    profile_image_url = serializers.SerializerMethodField()  # ✅ 수정
    like_count = serializers.IntegerField(source='likes.count', read_only=True)
    comment_count = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    nickname = serializers.CharField(source='user.nickname', read_only=True)

    class Meta:
        model = Post
        fields = [
            'id', 'title', 'content', 'username', 'user_id', 'nickname',
            'profile_image_url', 'created_at', 'image',
            'like_count', 'comment_count',
        ]

    def get_profile_image_url(self, obj):
        request = self.context.get('request', None)
        user = getattr(obj, 'user', None)

        if user and user.profile_image:
            try:
                if request:
                    return request.build_absolute_uri(user.profile_image.url)
                else:
                    return user.profile_image.url  # fallback (상대 경로 반환)
            except ValueError:
                pass
        return None




    def get_comment_count(self, obj):
        return obj.comments.count()

    def get_image(self, obj):
        request = self.context.get('request')
        if obj.image and hasattr(obj.image, 'url'):
            return request.build_absolute_uri(obj.image.url)
        return None


