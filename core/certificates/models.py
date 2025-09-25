from django.db import models

# Create your models here.
import uuid
from django.db import models

class Certificate(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    program = models.CharField(max_length=40)   # Course / Internship
    title = models.CharField(max_length=200)    # Course/Internship Title
    duration = models.CharField(max_length=120, blank=True)
    completion_date = models.DateField()

    certificate_id = models.CharField(max_length=16, unique=True, editable=False)
    qr_code = models.ImageField(upload_to='qrcodes/', blank=True, null=True)
    pdf = models.FileField(upload_to='certificates/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.certificate_id:
            self.certificate_id = uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} — {self.title}"
