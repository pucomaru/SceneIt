from django.contrib import admin
from .models import Movie, MovieLike, Rating

admin.site.register(Movie)
admin.site.register(MovieLike)
admin.site.register(Rating)


# Register your models here.
