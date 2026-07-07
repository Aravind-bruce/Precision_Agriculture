from django.db import models

class PlantCatalog(models.Model):
    image = models.ImageField(upload_to='plant_images/')
    prediction = models.CharField(max_length=255)
    score = models.FloatField(default=0)  # Store prediction percentage
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.prediction} - {self.uploaded_at.strftime('%d %b %Y %H:%M:%S')}"
