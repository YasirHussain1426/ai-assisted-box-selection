from django.contrib import admin
from .models import Boxes, Product

# Register your models here.
@admin.register(Boxes)
class BoxAdmin(admin.ModelAdmin):
    list_display = ('name', 'length', 'width', 'height', 'max_weight', 'cost', 'volume')
    search_fields = ('name',)
    
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'length', 'width', 'height', 'weight', 'volume')
    search_fields = ('name',)