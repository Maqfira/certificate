from django.urls import path
from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("verify/", views.verify_certificate, name="verify_certificate"),
    path("preview/<cert_id>/", views.preview_certificate, name="preview_certificate"),
    path("download/<cert_id>/", views.download_certificate, name="download_certificate"),
    path("submit/", views.submit_form, name="submit_form"),
]