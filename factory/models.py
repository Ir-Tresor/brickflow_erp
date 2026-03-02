from django.db import models
from django.contrib.auth.models import User

class Company(models.Model):
    name = models.CharField(max_length=255)
    owner = models.OneToOneField(User, on_delete=models.CASCADE, related_name='managed_company')
    def __str__(self): return self.name

class UserProfile(models.Model):
    ROLE_CHOICES = [('ADMIN', 'Administrateur'), ('COMPTABLE', 'Financier'), ('VENDEUR', 'Vendeur')]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='VENDEUR')

class Ingredient(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    stock_quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    unit = models.CharField(max_length=20, default='kg') 
    def __str__(self): return self.name

class Product(models.Model):
    CATEGORY_CHOICES = [('BLOC', 'Bloc Béton'), ('PAVE', 'Pavé'), ('BETON', 'Béton')]
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='BLOC')
    dimensions = models.CharField(max_length=50, blank=True)
    unit = models.CharField(max_length=20, default='PIECE')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    stock_available = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    def __str__(self): return f"{self.name} ({self.dimensions})"

class Recipe(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='recipes')
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity_needed = models.DecimalField(max_digits=10, decimal_places=5)

class ProductionLog(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity_produced = models.IntegerField()
    date_production = models.DateTimeField(auto_now_add=True)

class Sale(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity_sold = models.IntegerField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    date_sale = models.DateTimeField(auto_now_add=True)

class Expense(models.Model):
    CATEGORY_CHOICES = [('SALAIRE', 'Salaires'), ('LOYER', 'Loyer'), ('AUTRE', 'Autre')]
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    description = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='AUTRE')
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    date_expense = models.DateTimeField(auto_now_add=True)

    # --- NOUVEAU MODÈLE CLIENT ---
class Customer(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=255, verbose_name="Nom du Client")
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Téléphone")
    total_debt = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Dette Totale")

    def __str__(self):
        return f"{self.name} (Dette: {self.total_debt} FCFA)"

# --- MODÈLE VENTE MIS À JOUR ---
class Sale(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name='sales')
    quantity_sold = models.IntegerField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Montant Versé")
    balance_due = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Reste à Payer")
    date_sale = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Calcul automatique du reste à payer avant de sauvegarder
        self.balance_due = self.total_price - self.amount_paid
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Vente: {self.product.name} à {self.customer.name if self.customer else 'Client Divers'}"