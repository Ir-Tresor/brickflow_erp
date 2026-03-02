from django.contrib import admin
from .models import Company, UserProfile, Ingredient, Product, Recipe, ProductionLog, Sale, Expense

class RecipeInline(admin.TabularInline):
    model = Recipe
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'dimensions', 'price', 'unit', 'stock_available', 'is_active')
    list_filter = ('category', 'is_active', 'company')
    inlines = [RecipeInline]

@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('name', 'stock_quantity', 'unit', 'company')

admin.site.register(UserProfile)
admin.site.register(Company)
admin.site.register(ProductionLog)
admin.site.register(Sale)
admin.site.register(Expense)