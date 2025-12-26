from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Post, Comment, PostLike
from .serializers import PostSerializer, CommentSerializer, PostListSerializer, PostDetailSerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status

# 사용자 활동 조회 
class MyActivityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        posts = Post.objects.filter(user=user)
        comments = Comment.objects.filter(user=user)
        liked_posts = Post.objects.filter(likes__user=user).distinct()

        post_serializer = PostSerializer(posts, many=True)
        comment_serializer = CommentSerializer(comments, many=True)
        liked_post_serializer = PostSerializer(liked_posts, many=True)

        return Response({
            'my_posts': post_serializer.data,
            'my_comments': comment_serializer.data,
            'liked_posts': liked_post_serializer.data,
        })
    

# 게시글 리스트 조회와 작성
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def post_list_create(request):
    if request.method == 'GET':
        posts = Post.objects.all().order_by('-created_at')
        serializer = PostListSerializer(posts, many=True, context={'request': request})  # ✅ 여기!
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = PostSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)



# 게시글 상세 조회 + 댓글 조회
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def post_detail(request, post_id):
    try:
        post = Post.objects.get(id=post_id)
    except Post.DoesNotExist:
        return Response({'error': 'Post not found'}, status=404)

    post_serializer = PostDetailSerializer(post, context={'request': request})
    comments = Comment.objects.filter(post=post).order_by('created_at')
    comment_serializer = CommentSerializer(comments, many=True, context={'request': request})

    # 좋아요 누른 사용자 리스트 반환 (username 기준)
    # ✅ 수정된 코드 (정답)
    post_likes = PostLike.objects.filter(post=post).values_list('user__username', flat=True)

    return Response({
        'post': post_serializer.data,
        'comments': comment_serializer.data,
        'post_likes': post_likes,
        'current_user': request.user.username,
        'current_user_id': request.user.id
    })



# 게시글에 댓글 달기
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_comment(request, post_id):
    try:
        post = Post.objects.get(id=post_id)
    except Post.DoesNotExist:
        return Response({'error': 'Post not found'}, status=404)

    serializer = CommentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user, post=post)
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_post_like(request, post_id):
    user = request.user
    try:
        post = Post.objects.get(id=post_id)
    except Post.DoesNotExist:
        return Response({"error": "Post not found."}, status=404)

    like_obj, created = PostLike.objects.get_or_create(user=user, post=post)
    if not created:
        like_obj.delete()
        return Response({"liked": False}, status=200)
    return Response({"liked": True}, status=201)


# 댓글 삭제 / 수정
@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def edit_or_delete_comment(request, comment_id):
    try:
        comment = Comment.objects.get(id=comment_id)
    except Comment.DoesNotExist:
        return Response({'error': '댓글을 찾을 수 없습니다.'}, status=404)

    if comment.user != request.user:
        return Response({'error': '본인 댓글만 수정 또는 삭제할 수 있습니다.'}, status=403)

    if request.method == 'PUT':
        serializer = CommentSerializer(comment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=200)
        return Response(serializer.errors, status=400)

    elif request.method == 'DELETE':
        try:
            comment.delete()
            return Response(status=204)
        except Exception as e:
            print('댓글 삭제 중 오류:', e)
            return Response({'error': '댓글 삭제 중 서버 오류 발생'}, status=500)

# 게시물 삭제/수정정
@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def edit_or_delete_post(request, post_id):
    try:
        post = Post.objects.get(id=post_id)
    except Post.DoesNotExist:
        return Response({'error': '게시글을 찾을 수 없습니다.'}, status=404)

    if post.user != request.user:
        return Response({'error': '본인 게시글만 수정 또는 삭제할 수 있습니다.'}, status=403)

    if request.method == 'PUT':
        serializer = PostSerializer(post, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    elif request.method == 'DELETE':
        post.delete()
        return Response(status=204)
