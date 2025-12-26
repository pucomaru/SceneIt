<template>
    <div class="community-wrapper">
  
        <!-- 검색 + 버튼 묶음 -->
        <div class="top-bar">
            <div class="search-bar">
                <input
                v-model="searchQuery"
                type="text"
                placeholder="검색어를 입력하세요"
                />
                <span class="search-icon"></span>
            </div>

            <button @click="showCreateModal = true" class="write-btn">게시물 작성</button>
            <PostCreate v-if="showCreateModal" @close="showCreateModal = false" @created="refreshPosts" />
        </div>

  
      <div v-if="posts.length === 0" class="no-post">
        작성된 글이 없어요!
      </div>
  
      <div v-else class="post-list">
        <div class="post-card" v-for="post in filteredPosts" :key="post.id" @click="goToDetail(post.id)">
          <div class="post-header">
            <!-- 프로필 이미지 + 작성자 -->
            <div class="author-info">
              <img
                class="avatar"
                :src="getProfileImageUrl(post)"
                alt="profile"
                @error="handleImageError"
                @click.stop="openUserProfile(post.user_id)"
              />
              <span class="username" @click.stop="openUserProfile(post.user_id)">  <!-- ✅ 여기도 추가 -->
                {{ post.nickname || post.username }}
              </span>
              <span class="created-at">{{ formatDate(post.created_at) }}</span>
            </div>  
          </div>
  
          <!-- 제목 -->
          <h3 class="post-title">{{ post.title }}</h3>
  
          <!-- 내용 -->
          <p class="post-content">{{ post.content }}</p>
  
          <!-- 첨부 이미지 -->
          <img
            v-if="post.image"
            class="post-image"
            :src="getPostImageUrl(post.image)"
            alt="post image"
          />
  
          <!-- 좋아요 / 댓글 수 -->
          <!-- 좋아요 / 댓글 수 -->
          <div class="post-footer">
            <!-- post-card 내부 -->
            <div class="count-box">
              <div class="like-count" @click.stop="toggleLikeFromList(post)">
                <img
                  class="like-icon"
                  :src="isPostLiked(post.id) ? heartFilled : heartOutline"
                  @click.stop="toggleLikeFromList(post)"
                  alt="like"
                />
                <span>{{ post.like_count }}</span>
              </div>
              <div class="comment-count">
                <img class="comment-icon" :src="commentImg" alt="댓글" />
                <span>{{ post.comment_count }}</span>
              </div>

            </div>
          </div>

        </div>
      </div>
      <!-- 게시물 상세보기 모달 -->
      <div class="modal-overlay" v-if="selectedPost" @click.self="closeModal">
        <div class="modal-card">
            <button class="close-btn" @click="closeModal">✕</button>

            <div class="modal-left">
            <div class="author-box">
                <img class="avatar" :src="getProfileImageUrl(selectedPost)" />
                <div>
                <strong>{{ selectedPost.nickname || selectedPost.username }}</strong><br />
                <span class="created-at">{{ formatDate(selectedPost.created_at) }}</span>
                </div>
            </div>
            <!-- 게시물 수정/삭제 버튼 -->
            <!-- 수정 중일 때 -->
            <div v-if="isEditing">
              <input v-model="editedTitle" class="edit-input" />
              <textarea v-model="editedContent" class="edit-textarea"></textarea>
              <button @click="saveEdit">저장</button>
              <button @click="cancelEdit">취소</button>
            </div>

            <!-- 수정 중이 아닐 때 원래 내용 보여줌 -->
            <div v-else>
              <div class="post-title-wrapper">
                <h2 class="post-title">{{ selectedPost.title }}</h2>
                <div
                  v-if="currentUserId === selectedPost.user_id"
                  class="edit-delete-buttons"
                >
                  <button @click.stop="toggleEditMenu">⋮</button>
                  <div v-if="showEditMenu" class="edit-menu" @click.stop>
                    <button @click="startEdit">수정</button>
                    <button @click="deletePost">삭제</button>
                  </div>
                </div>
              </div>
              <p class="post-content">{{ selectedPost.content }}</p>
            </div>

            <img
                v-if="selectedPost.image"
                class="post-image"
                :src="getPostImageUrl(selectedPost.image)"
                alt="post image"
            />
            <!-- 게시글 상세 보기 내부 -->
            <div class="post-footer">
              <div class="count-box">
                <div class="like-count" @click.stop="toggleLike">
                  <img
                    class="like-icon"
                    :src="liked ? heartFilled : heartOutline"
                    alt="like"
                  />
                  <span>{{ selectedPost?.like_count ?? 0 }}</span>
                </div>
                <div class="comment-count">
                  <img class="comment-icon" :src="commentImg" alt="댓글" />
                  <span>{{ selectedPost?.comment_count ?? comments.length }}</span>
                </div>
              </div>
            </div>



            <input v-model="newComment" placeholder="댓글을 남겨보세요." class="comment-input" />
            <button class="submit-btn" @click="submitComment">댓글 작성</button>
            </div>

            <div class="modal-right">
              <h3>댓글</h3>
              <ul class="comment-list">
                <li v-for="c in comments" :key="c.id" class="comment-item">
                  <div class="comment-header">
                    <div class="author-info">
                      <img
                        class="avatar"
                        :src="getProfileImageUrl(c)"
                        @error="handleImageError"
                        @click="openUserProfile(c.user_id)"
                        style="cursor: pointer"
                      />
                      <strong>{{ c.nickname || c.username }}</strong>
                    </div>

                    <!-- ✅ 유저 이름 옆에 토글 붙이기 -->
                    <div
                      v-if="currentUserId === c.user_id"
                      class="comment-edit-buttons"
                      @click.stop
                    >
                      <button @click.stop="toggleCommentMenu(c.id)">⋮</button>
                      <div
                        v-if="showCommentMenuId === c.id"
                        class="edit-menu"
                        @click.stop
                      >
                        <button @click="startCommentEdit(c)">수정</button>
                        <button @click="deleteComment(c.id)">삭제</button>
                      </div>
                    </div>
                  </div>
                  
                  

                  <!-- 수정 중일 때는 textarea -->
                  <div v-if="editingCommentId === c.id">
                    <textarea v-model="editedCommentContent" class="edit-comment-textarea" />
                    <button @click="saveCommentEdit(c.id)">저장</button>
                    <button @click="cancelCommentEdit">취소</button>
                  </div>

                  <!-- 수정 중이 아닐 때는 일반 텍스트 -->
                  <div v-else>
                    <p class="comment-text">{{ c.content }}</p>
                  </div>
                </li>

              </ul>
          </div>
        </div>
      </div>
    </div>
    <!-- 사용자 프로필 모달 -->
    <div class="user-modal-overlay" v-if="selectedUser" @click.self="closeUserModal">
      <div class="user-modal">
        <!-- 유저 정보 -->
        <div class="user-profile-section">
          <img :src="selectedUser.profile_image_url || defaultProfileImage" class="user-avatar" />
          <h2 class="user-name">{{ selectedUser.nickname || selectedUser.username }}</h2>
          <button
            v-if="selectedUser.id !== currentUserId"
            @click="toggleFollow"
            class="follow-btn"
          >
            {{ isFollowing ? '언팔로우' : '팔로우' }}
          </button>
          <div class="follow-stats">
            <span>팔로워 {{ followerCount }}</span>
            <span>팔로잉 {{ followingCount }}</span>
          </div>
        </div>

        <!-- 탭 메뉴 -->
        <div class="user-tabs">
          <button :class="{ active: userTab === 'likes' }" @click="userTab = 'likes'">
            좋아하는 영화
          </button>
          <button :class="{ active: userTab === 'reviews' }" @click="userTab = 'reviews'">
            작성한 리뷰
          </button>
        </div>

        <!-- 탭 콘텐츠 -->
        <div class="user-content">
          <div v-if="userTab === 'likes'" class="movie-slider-wrapper">

            <div class="poster-scroll" ref="movieListRef">
              <img
                v-for="movie in likedMovies"
                :key="movie.id"
                :src="getMoviePosterUrl(movie.poster_url)"
                class="movie-poster"
                @click="goToMovieDetail(movie.tmdb_id)"
              />
            </div>

          </div>
          <div v-else-if="likedMovies.length === 0">좋아한 영화가 없습니다.</div>


          <div v-else class="review-list">
            <div v-if="userReviews.length === 0">작성한 리뷰가 없습니다.</div>
            <ul>
              <li
                v-for="review in userReviews"
                :key="review.id"
                @click="goToMovieDetail(review.movie_id)"
              >
                <strong>{{ review.movie_title }}</strong> - {{ review.content }}
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>

  </template>
  
  <script setup>
  import { ref, onMounted, computed, onUnmounted } from 'vue'
  import axios from '@/axios'
  import { useRoute, useRouter } from 'vue-router'
  import defaultProfileImage from '@/assets/images/image.png'
  import PostCreate from '@/components/community/PostCreate.vue'
  import heartFilled from '@/assets/images/heart-filled.png'
  import heartOutline from '@/assets/images/heart-outline.png'
  import commentImg from '@/assets/images/comment.png'


  const selectedPost = ref(null);
  const comments = ref([]);
  const newComment = ref('');
  const liked = ref(false);
  const currentUser = ref('');
  const editingCommentId = ref(null);
  const editedCommentContent = ref('');
  const selectedUser = ref(null);
  const currentUserId = ref(null);
  const isFollowing = ref(false);
  const followerCount = ref(0);
  const followingCount = ref(0);
  const likedMovies = ref([]);
  const userReviews = ref([]);
  const userTab = ref('likes');
  const posts = ref([])
  const router = useRouter()
  const searchQuery = ref('')
  const route = useRoute()
  const showCreateModal = ref(false)
  const showEditMenu = ref(false)
  const movieListRef = ref(null)
  const postLikes = ref({})


  function toggleEditMenu(event) {
    event.stopPropagation()
    showEditMenu.value = !showEditMenu.value
  }
  const goToMovieDetail = (tmdb_id) => {
    router.push(`/movie/${tmdb_id}`)
    }
  // onMounted에 이벤트 추가 (선택)
  onMounted(() => {
    document.addEventListener('click', closeEditMenu)
  })

  onUnmounted(() => {
    document.removeEventListener('click', closeEditMenu)
  })

  function closeEditMenu(e) {
    const editMenuEl = document.querySelector('.edit-menu')
    if (editMenuEl && !editMenuEl.contains(e.target)) {
      showEditMenu.value = false
    }
  }

  const showCommentMenuId = ref(null)

function toggleCommentMenu(commentId) {
  if (showCommentMenuId.value === commentId) {
    showCommentMenuId.value = null
  } else {
    showCommentMenuId.value = commentId
  }
}
function isPostLiked(postId) {
  return postLikes.value[postId] ?? false
}

function closeCommentMenus(event) {
  const menus = document.querySelectorAll('.edit-menu')
  const clickedInsideMenu = Array.from(menus).some(menu =>
    menu.contains(event.target)
  )
  if (!clickedInsideMenu) {
    showCommentMenuId.value = null
  }
}

onMounted(() => {
  document.addEventListener('click', closeCommentMenus)
})

onUnmounted(() => {
  document.removeEventListener('click', closeCommentMenus)
})

// 프로필 클릭 시 호출
async function openUserProfile(userId) {
  try {
    const token = localStorage.getItem('access_token')
    const config = { headers: { Authorization: `Bearer ${token}` } }

    const res = await axios.get(`/api/accounts/${userId}/profile/`, config)
    selectedUser.value = res.data.user
    followerCount.value = res.data.follower_count
    followingCount.value = res.data.following_count
    isFollowing.value = res.data.is_following
    likedMovies.value = res.data.liked_movies
    userReviews.value = res.data.reviews
    userTab.value = 'likes'
  } catch (e) {
    console.error('사용자 프로필 조회 실패:', e)
  }
}

const fetchUserProfile = async (userId) => {
  try {
    const token = localStorage.getItem('access_token')
    const config = { headers: { Authorization: `Bearer ${token}` } }
    const res = await axios.get(`/api/accounts/${userId}/profile/`, {
      headers: {
        Authorization: `Bearer ${token}`
      }
    })
    profileUser.value = res.data.user
    followerCount.value = res.data.follower_count
    followingCount.value = res.data.following_count
    isFollowing.value = false // 이건 별도로 follow 여부 API 요청해야 함
    showProfileModal.value = true
  } catch (err) {
    console.error('프로필 조회 실패', err)
  }
}


function closeUserModal() {
  selectedUser.value = null
}

async function refreshPosts() {
  try {
    const token = localStorage.getItem('access_token')
    const config = token ? { headers: { Authorization: `Bearer ${token}` } } : {}

    // 로그인한 유저 정보 가져오기
    const userRes = await axios.get('/api/accounts/user/', config)
    currentUser.value = userRes.data.username

    const res = await axios.get('/api/community/posts/', config)
    posts.value = res.data

    res.data.forEach(post => {
      postLikes.value[post.id] = post.is_liked
    })

  } catch (error) {
    console.error('게시글 다시 불러오기 실패:', error)
  }
}

async function toggleFollow() {
  try {
    const res = await axios.post(`/api/accounts/${selectedUser.value.id}/follow/`, null, {
      headers: { Authorization: `Bearer ${localStorage.getItem('access_token')}` },
    })
    isFollowing.value = res.data.followed
    followerCount.value += res.data.followed ? 1 : -1
  } catch (e) {
    console.error('팔로우 실패:', e)
  }
}

async function toggleLike() {
  if (!selectedPost.value || !selectedPost.value.id) {
    console.warn('❌ selectedPost가 설정되지 않음');
    return;
  }

  try {
    const res = await axios.post(`/api/community/posts/${selectedPost.value.id}/like/`)
    liked.value = res.data.liked

    if (typeof selectedPost.value.like_count !== 'number') {
      selectedPost.value.like_count = 0
    }

    selectedPost.value.like_count += liked.value ? 1 : -1
    if (selectedPost.value.like_count < 0) {
      selectedPost.value.like_count = 0
    }

    // ✅ 목록에서도 숫자 갱신
    posts.value = posts.value.map(post =>
      post.id === selectedPost.value.id
        ? { ...post, like_count: selectedPost.value.like_count }
        : post
    )

    // ✅ 하트 상태(postLikes)도 갱신
    postLikes.value[selectedPost.value.id] = liked.value

  } catch (err) {
    console.error('좋아요 실패:', err)
  }
}


async function toggleLikeFromList(post) {
  try {
    const res = await axios.post(`/api/community/posts/${post.id}/like/`)
    const likedNow = res.data.liked

    // ✅ UI 업데이트
    post.like_count += likedNow ? 1 : -1
    if (post.like_count < 0) post.like_count = 0

    postLikes.value = {
      ...postLikes.value,
      [post.id]: likedNow,
    }

  } catch (e) {
    console.error('리스트에서 좋아요 실패:', e)
  }
}



async function goToDetail(postId) {
  try {
    const res = await axios.get(`/api/community/posts/${postId}/detail/`)
    const post = res.data.post

    // ✅ currentUser 먼저 세팅
    currentUserId.value = res.data.current_user_id
    currentUser.value = res.data.current_user

    // 좋아요 여부 판별
    liked.value = res.data.post_likes?.includes(currentUser.value) ?? false

    post.like_count = typeof post.like_count === 'number' ? post.like_count : 0
    post.comment_count = Array.isArray(res.data.comments) ? res.data.comments.length : 0

    selectedPost.value = post
    comments.value = res.data.comments
  } catch (e) {
    console.error('상세 조회 실패:', e)
  }
}




function closeModal() {
  selectedPost.value = null
  newComment.value = ''
}

async function submitComment() {
  if (!newComment.value.trim()) return

  try {
    const res = await axios.post(`/api/community/posts/${selectedPost.value.id}/comments/`, {
      content: newComment.value,
    })
    comments.value.push(res.data)
    newComment.value = ''

    // ✅ 댓글 수 증가
    if (typeof selectedPost.value.comment_count === 'number') {
      selectedPost.value.comment_count += 1
    } else {
      selectedPost.value.comment_count = comments.value.length
    }


// ✅ 여기!! 전체 게시글 리스트도 갱신
posts.value = posts.value.map(post =>
  post.id === selectedPost.value.id
    ? { ...post, comment_count: selectedPost.value.comment_count }
    : post
)

  } catch (e) {
    console.error('댓글 작성 실패:', e)
  }
}

function getMoviePosterUrl(url) {
  if (!url) return defaultPoster
  return url.startsWith('http') ? url : `http://localhost:8000${url}`
}



  const filteredPosts = computed(() => {
    return posts.value.filter(post =>
        post.title.includes(searchQuery.value) ||
        post.content.includes(searchQuery.value)
      )
    })

  // 프로필 이미지 URL 처리 함수 (다양한 데이터 구조 대응)
const getProfileImageUrl = (obj) => {
  const imagePath = obj.profile_image_url || ''

  if (!imagePath || imagePath.trim() === '') {
    return defaultProfileImage  // ❗ 기본 이미지 사용
  }

  return imagePath.startsWith('http')
    ? imagePath
    : `http://localhost:8000${imagePath}`
}





  // 이미지 로드 에러 처리
  const handleImageError = (event) => {
    console.log('Image load failed, using default image')
    event.target.src = defaultProfileImage
  }

  // 게시물 이미지 URL 처리 함수 
  const getPostImageUrl = (imageUrl) => {
    if (!imageUrl) return null
    if (imageUrl.startsWith('http')) return imageUrl
    return `http://localhost:8000${imageUrl}`
  }

onMounted(async () => {
  try {
    const token = localStorage.getItem('access_token')
    const config = token ? { headers: { Authorization: `Bearer ${token}` } } : {}

    // ✅ 현재 로그인한 유저 ID 먼저 받아오기
    const userRes = await axios.get('/api/accounts/user/', config)
    currentUserId.value = userRes.data.id

    // ✅ 게시글 목록 불러오기
    const res = await axios.get('/api/community/posts/', config)
    posts.value = res.data

    await refreshPosts()
    
    const postId = route.query.post
    if (postId) {
        goToDetail(postId)  // 기존 함수로 모달 자동 열림
    }

    // 디버깅 로그 그대로 유지해도 좋아
    console.log('Posts data:', res.data)
    if (res.data.length > 0) {
      console.log('First post object:', res.data[0])
      console.log('Available keys:', Object.keys(res.data[0]))
      console.log('profile_image_url:', res.data[0].profile_image_url)
      console.log('author object:', res.data[0].author)
    }
  } catch (error) {
    console.error('Failed to fetch posts or user info:', error)
  }
})

  
  function goToCreatePost() {
    router.push('/community/create')
  }
  
  
  function formatDate(datetimeStr) {
    const date = new Date(datetimeStr)
    return date.toLocaleDateString('ko-KR', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }


async function deletePost() {
  if (!confirm('정말 삭제하시겠습니까?')) return
  try {
    await axios.delete(`/api/community/posts/${selectedPost.value.id}/`)
    alert('삭제 완료!')

    posts.value = posts.value.filter(post => post.id !== selectedPost.value.id)

    // 🔥 강제 새로고침
    await refreshPosts()

    // 🔥 모달 닫기 (보장용으로 다시)
    closeModal()
    selectedPost.value = null

  } catch (e) {
    console.error('삭제 실패:', e)
    alert('삭제 중 오류 발생')
  }
}



const isEditing = ref(false)
const editedTitle = ref('')
const editedContent = ref('')

function startEdit() {
  isEditing.value = true
  editedTitle.value = selectedPost.value.title
  editedContent.value = selectedPost.value.content
}

function cancelEdit() {
  isEditing.value = false
}

async function saveEdit() {
  try {
    const res = await axios.put(`/api/community/posts/${selectedPost.value.id}/`, {
      title: editedTitle.value,
      content: editedContent.value,
    })

    selectedPost.value.title = res.data.title
    selectedPost.value.content = res.data.content
    isEditing.value = false

    // 목록도 업데이트
    posts.value = posts.value.map(post =>
      post.id === selectedPost.value.id
        ? { ...post, title: res.data.title, content: res.data.content }
        : post
    )

    alert('수정 완료!')
  } catch (e) {
    console.error('수정 실패:', e)
    alert('수정 중 오류 발생')
  }
}

function startCommentEdit(comment) {
  editingCommentId.value = comment.id
  editedCommentContent.value = comment.content
}

function cancelCommentEdit() {
  editingCommentId.value = null
  editedCommentContent.value = ''
}

async function saveCommentEdit(commentId) {
  try {
    const res = await axios.put(`/api/community/comments/${commentId}/`, {
      content: editedCommentContent.value
    })

    // comments 배열에서 수정
    comments.value = comments.value.map(c =>
      c.id === commentId ? { ...c, content: res.data.content } : c
    )

    cancelCommentEdit()
    alert('댓글 수정 완료!')
  } catch (e) {
    console.error('댓글 수정 실패:', e)
    alert('댓글 수정 중 오류 발생')
  }
}

async function deleteComment(commentId) {
  if (!confirm('댓글을 삭제하시겠습니까?')) return

  try {
    await axios.delete(`/api/community/comments/${commentId}/`)

    // ✅ 댓글 리스트에서 삭제
    comments.value = comments.value.filter(c => c.id !== commentId)

    // ✅ 댓글 수 직접 감소
    if (typeof selectedPost.value.comment_count === 'number' && selectedPost.value.comment_count > 0) {
      selectedPost.value.comment_count -= 1
    } else {
      // 혹시 모를 예외 대비
      selectedPost.value.comment_count = comments.value.length
    }

    posts.value = posts.value.map(post =>
      post.id === selectedPost.value.id
        ? { ...post, comment_count: selectedPost.value.comment_count }
        : post
)

    alert('댓글이 삭제되었습니다.')
  } catch (e) {
    console.error('댓글 삭제 실패:', e)
    alert('댓글 삭제 중 오류 발생')
  }
}




  </script>

<style>
html, body, #app {
  height: 100%;
  margin: 0;
  padding: 0;
  background-color: #DCDCDC;
  font-family: "Poppins", sans-serif;
}
</style>
  
<style scoped>
.community-wrapper {
  max-width: 600px;
  margin: 0 auto;
  padding: 40px 20px;
  background-color: #DCDCDC;
  min-height: 100vh;
}

.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 24px;
}

/* 검색창 영역 */
.search-bar {
  position: relative;
  flex-grow: 1;
  min-width: 0;
  max-width: calc(100% - 120px);
}

.search-bar input {
  width: 100%;
  padding: 12px 40px 12px 20px;
  border-radius: 30px;
  border: none;
  font-size: 14px;
  outline: none;
  background-color: white;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
  box-sizing: border-box;
}

/* 검색 아이콘 */
.search-icon {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
  color: #666;
  font-size: 16px;
  pointer-events: none;
}

/* 버튼은 고정 너비로 줄지 않게 */
.write-btn {
  flex-shrink: 0;
  padding: 10px 18px;
  border: 1px solid #999;
  background: transparent;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
  min-width: 100px;
}

.like-icon {
  width: 20px;
  height: 20px;
  cursor: pointer;
  margin-right: 8px;
  transition: transform 0.1s ease-in-out;
}

.like-icon:hover {
  transform: scale(1.1);
}

.comment-icon {
  width: 19px;
  height: 18px;
  margin-right: 4px;
  vertical-align: middle;
}

.post-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.post-card {
  background: white;
  padding: 20px;
  border-radius: 16px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.06);
  cursor: pointer;
  overflow: visible;
}

.post-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.post-image {
  display: block;
  width: auto;
  max-width: 100%;
  height: auto;
  max-height: 240px;
  margin: 10px;
  border-radius: 12px;
}

.author-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  object-fit: cover;
}

.username {
  font-family: "Poppins", sans-serif;
  font-weight: 500;
  font-size: 14px;
}

.created-at {
  font-size: 12px;
  font-family: "Poppins", sans-serif;
  color: #999;
}

.post-title {
  font-size: 16px;
  font-family: "Poppins", sans-serif;
  font-weight: bold;
  margin-bottom: 6px;
}

.post-content {
  font-family: "Poppins", sans-serif;
  font-size: 14px;
  color: #333;
  margin-bottom: 8px;
  white-space: pre-line;
}

.post-footer-detail {
  display: flex;
  flex-direction: column; /* ✅ 위-아래로 배치 */
  gap: 6px;
  margin-top: 10px;
}

.post-title-wrapper {
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: relative;
}

.count-box {
  display: flex;
  gap: 16px;
  align-items: center;
  font-size: 14px;
  color: #555;
}

.like-count,
.comment-count {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
}


.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 999;
  display: flex;
  justify-content: center;
  align-items: center;
}

.modal-card {
  display: flex;
  width: 90%;
  max-width: 960px;
  height: 80vh;
  background: white;
  border-radius: 16px;
  overflow: hidden;
  position: relative;
}

.close-btn {
  position: absolute;
  top: 16px;
  right: 20px;
  font-size: 20px;
  background: transparent;
  border: none;
  cursor: pointer;
}

.modal-left {
  flex: 3;
  padding: 32px;
  overflow-y: auto;
}

.modal-right {
  flex: 2;
  padding: 32px;
  border-left: 1px solid #ddd;
  background: #fafafa;
  overflow-y: auto;
}

.author-box {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.comment-input {
  width: 100%;
  padding: 10px 14px;
  border-radius: 20px;
  border: 1px solid #ccc;
  margin-top: 16px;
}

.submit-btn {
  background: black;
  color: white;
  border: none;
  padding: 8px 16px;
  margin-top: 10px;
  border-radius: 8px;
  cursor: pointer;
}

.comment-list {
  list-style: none;
  padding: 0;
  margin-top: 16px;
}

.comment-list li {
  margin-bottom: 12px;
  border-bottom: 1px solid #c4c4c4;
  padding-bottom: 8px;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: relative; /* ✅ 이거 중요! */
}

.comment-edit-buttons {
  position: relative; /* ✅ 메뉴 기준점 */
}

.comment-edit-buttons button {
  background: none;
  border: none;
  font-size: 18px;
  cursor: pointer;
  padding: 4px;
}

.edit-menu {
  position: absolute;
  right: 0;
  top: 24px; /* ✅ 위로부터 간격 조정 */
  background: #fff;
  border: 1px solid #ccc;
  border-radius: 6px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.1);
  z-index: 1000;
  display: flex;
  flex-direction: column;
}

.edit-menu button {
  padding: 6px 12px;
  font-size: 13px;
  border: none;
  background: none;
  cursor: pointer;
  white-space: nowrap;
  text-align: left;
}



.edit-input {
  width: 100%;
  padding: 8px;
  font-size: 16px;
  margin-bottom: 8px;
}
.edit-textarea {
  width: 100%;
  height: 120px;
  padding: 8px;
  font-size: 14px;
  resize: vertical;
}

.edit-comment-textarea {
  width: 100%;
  height: 80px;
  margin-top: 6px;
  margin-bottom: 4px;
  padding: 6px;
  font-size: 14px;
}

.more-options {
  position: absolute;
  top: 16px;
  right: 50px;
}
.edit-menu {
  background: #fff;
  border: 1px solid #ccc;
  border-radius: 6px;
  position: absolute;
  right: 0;
  margin-top: 4px;
  display: flex;
  flex-direction: column;
}
.edit-menu button {
  padding: 6px 12px;
  font-size: 14px;
  border: none;
  background: none;
  cursor: pointer;
}


.comment-controls {
  margin-top: 4px;
  display: flex;
  gap: 8px;
}

/* 다른사람프로필보기 */
.user-modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 999;
}

.user-modal {
  background: white;
  border-radius: 16px;
  padding: 32px 24px;
  width: 100%;
  max-width: 640px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
  text-align: center;
}

.user-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
}

.user-avatar {
  width: 96px;
  height: 96px;
  border-radius: 50%;
  object-fit: cover;
  border: 1px solid #ccc;
}

.user-info h2 {
  font-size: 20px;
  font-weight: 600;
  margin-top: 6px;
}

.follow-btn {
  margin-top: 2px;
  padding: 4px 14px;
  font-size: 14px;
  border: 1px solid #aaa;
  background: none;
  border-radius: 6px;
  cursor: pointer;
}

.follow-stats {
  display: flex;
  justify-content: center;
  gap: 20px;
  font-size: 13px;
  color: #555;
  margin-top: 20px;
}

.user-tabs {
  display: flex;
  justify-content: center;
  margin-top: 24px;
  border-bottom: 1px solid #e0e0e0;
}

.user-tabs button {
  background: none;
  border: none;
  padding: 10px 16px;
  font-weight: 600;
  font-size: 15px;
  cursor: pointer;
  color: #555;
  position: relative;
}

.user-tabs .active {
  color: black;
  border-bottom: 3px solid black;
}

.movie-slider-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  overflow: hidden;
  padding: 10px 0;
}

.poster-scroll {
  display: flex;
  overflow-x: auto;
  scroll-behavior: smooth;
  gap: 16px;
  padding: 10px 40px; /* 버튼 간격 여유 */
  width: 100%;
}

.movie-poster {
  width: 120px;
  height: 180px;
  border-radius: 10px;
  flex-shrink: 0;
  cursor: pointer;
  object-fit: cover;
}


.review-list ul {
  list-style: none;
  padding: 0;
  margin: 20px 0 0 0;
}

.review-list li {
  text-align: left;
  padding: 8px 0;
  border-bottom: 1px solid #eee;
  cursor: pointer;
  font-size: 14px;
}

</style>