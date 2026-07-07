from django.db import models

class CropRecommendation(models.Model):
    
    soil = models.CharField(max_length=50)
    district = models.CharField(max_length=100)
    rainfall = models.CharField(max_length=20)

    temperature = models.FloatField()
    humidity = models.FloatField()

    recommended_crop = models.CharField(max_length=100)
    confidence = models.FloatField()

    profit = models.FloatField()
    risk = models.CharField(max_length=100)
    decision = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.recommended_crop} - {self.district}"