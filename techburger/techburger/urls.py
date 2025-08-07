from django.contrib import admin
from django.urls import path, include # Add 'include'
from django.conf import settings
from django.conf.urls.static import static

# Modify your existing urlpatterns to include the static files configuration
# for media and to include the app's urls (which we will create soon).
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('restaurant.urls')), # Add this line
]

# Add this line at the end of the file
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)