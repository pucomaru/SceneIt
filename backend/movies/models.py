from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator

class Genre(models.Model):
    tmdb_id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name
    
class Keyword(models.Model):
    tmdb_id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=50)

class Movie(models.Model):
    tmdb_id = models.PositiveIntegerField(unique=True)
    title = models.CharField(max_length=200)
    poster_url = models.URLField(max_length=255, blank=True, null=True)
    backdrop_url = models.URLField(max_length=255, blank=True, null=True)
    release_date = models.DateField(blank=True, null=True)
    overview = models.TextField(blank=True)
    runtime = models.PositiveIntegerField(blank=True, null=True)
    vote_average = models.FloatField(blank=True, null=True)
    available_ott = models.CharField(max_length=255, blank=True, null=True)
    keywords = models.ManyToManyField(Keyword, related_name='movies')
    genres = models.ManyToManyField(Genre, related_name='movies')

    def __str__(self):
        return self.title

class MovieLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'movie')  # 중복 좋아요 방지

    def __str__(self):
        return f'{self.user.username} likes {self.movie.title}'

class Rating(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    score = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        validators=[MinValueValidator(0.5), MaxValueValidator(5.0)]
    )
    content = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'movie')

    def __str__(self):
        return f'{self.user.username} rated {self.movie.title}: {self.score}'
    
class FeaturedPoster(models.Model):
    poster_url = models.URLField()

