from django.db import models

# Create your models here.
class Boxes(models.Model):
    name = models.CharField(max_length=100)
    length = models.FloatField(help_text="Internal length in cm")
    width = models.FloatField(help_text="Internal width in cm")
    height = models.FloatField(help_text="Internal height in cm")
    max_weight = models.FloatField(help_text="Maximum weight capacity in kg")
    cost = models.DecimalField(max_digits=8, decimal_places=2)

    @property
    def volume(self):
        return self.length * self.width * self.height

class Product(models.Model):
    name = models.CharField(max_length=100)
    length = models.FloatField(help_text="Length in cm")
    width = models.FloatField(help_text="Width in cm")
    height = models.FloatField(help_text="Height in cm")
    weight = models.FloatField(help_text="Weight in kg")

    @property
    def volume(self):
        return self.length * self.width * self.height