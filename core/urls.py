from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Admin Panel (Note: admin.site.urls, NOT admin.urls)
    path('admin/', admin.site.urls),

    # Include all paths from your tracker app
    path('', include('tracker.urls')),
]

# Serves media files (photos/QR codes) during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)