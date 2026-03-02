from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Company, Ingredient, Product, Recipe, ProductionLog, Sale, Expense, Customer
from decimal import Decimal
import datetime

# --- BIBLIOTHEQUES POUR PDF ---
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from io import BytesIO

@login_required
def dashboard(request):
    """Tableau de bord principal : Indicateurs financiers, Dettes et Activités"""
    company = request.user.managed_company
    profile = request.user.profile

    # 1. Calculs financiers (Module 7)
    total_sales = Sale.objects.filter(company=company).aggregate(Sum('total_price'))['total_price__sum'] or 0
    total_expenses = Expense.objects.filter(company=company).aggregate(Sum('amount'))['amount__sum'] or 0
    net_profit = total_sales - total_expenses

    # 2. Gestion des Dettes (Module Clients)
    debtors = Customer.objects.filter(company=company, total_debt__gt=0).order_by('-total_debt')[:5]

    # 3. Activités récentes
    last_productions = ProductionLog.objects.filter(company=company).order_by('-date_production')[:5]
    last_sales = Sale.objects.filter(company=company).order_by('-date_sale')[:5]

    context = {
        'company': company,
        'profile': profile,
        'total_sales': total_sales,
        'total_expenses': total_expenses,
        'net_profit': net_profit,
        'debtors': debtors,
        'last_productions': last_productions,
        'last_sales': last_sales,
        'today': datetime.date.today(),
    }
    return render(request, 'factory/dashboard.html', context)

@login_required
def inventory(request):
    """Affichage des stocks de matières premières"""
    ingredients = Ingredient.objects.filter(company=request.user.managed_company)
    return render(request, 'factory/inventory.html', {'ingredients': ingredients})

@login_required
def create_customer(request):
    """Enregistrement d'un nouveau client"""
    if request.method == "POST":
        Customer.objects.create(
            company=request.user.managed_company,
            name=request.POST.get('name'),
            phone=request.POST.get('phone')
        )
        return redirect('dashboard')
    return render(request, 'factory/create_customer.html')

@login_required
def create_production(request):
    """Production avec déduction automatique des matières premières"""
    company = request.user.managed_company
    products = Product.objects.filter(company=company, is_active=True)

    if request.method == "POST":
        product = get_object_or_404(Product, id=request.POST.get('product'), company=company)
        quantity = int(request.POST.get('quantity'))

        # Log de production et mise à jour stock produit fini
        ProductionLog.objects.create(company=company, product=product, quantity_produced=quantity)
        product.stock_available += quantity
        product.save()

        # Déduction selon la recette
        recipes = Recipe.objects.filter(product=product)
        for item in recipes:
            consommation = Decimal(quantity) * item.quantity_needed
            item.ingredient.stock_quantity -= consommation
            item.ingredient.save()

        return redirect('dashboard')
    return render(request, 'factory/create_production.html', {'products': products})

@login_required
def create_sale(request):
    """Vente avec gestion de client et calcul automatique de dette"""
    company = request.user.managed_company
    products = Product.objects.filter(company=company)
    customers = Customer.objects.filter(company=company)
    
    if request.method == "POST":
        product = get_object_or_404(Product, id=request.POST.get('product'), company=company)
        customer = get_object_or_404(Customer, id=request.POST.get('customer'), company=company)
        qty = int(request.POST.get('quantity'))
        paid = Decimal(request.POST.get('amount_paid', 0))
        
        if qty <= product.stock_available:
            total = Decimal(qty) * product.price
            sale = Sale.objects.create(
                company=company, product=product, customer=customer,
                quantity_sold=qty, total_price=total, amount_paid=paid
            )
            
            # Mise à jour dette client et stock produit
            customer.total_debt += sale.balance_due
            customer.save()
            product.stock_available -= qty
            product.save()
            
            return redirect('dashboard')
            
    return render(request, 'factory/create_sale.html', {'products': products, 'customers': customers})

@login_required
def create_expense(request):
    """Enregistrement des charges financières"""
    if request.method == "POST":
        Expense.objects.create(
            company=request.user.managed_company,
            description=request.POST.get('description'),
            category=request.POST.get('category'),
            amount=Decimal(request.POST.get('amount'))
        )
        return redirect('dashboard')
    return render(request, 'factory/create_expense.html', {'categories': Expense.CATEGORY_CHOICES})

@login_required
def export_delivery_note(request, sale_id):
    """Génération du Bon de Livraison PDF"""
    sale = get_object_or_404(Sale, id=sale_id, company=request.user.managed_company)
    template = get_template('factory/delivery_note_pdf.html')
    html = template.render({'sale': sale, 'company': request.user.managed_company, 'today': datetime.datetime.now()})
    result = BytesIO()
    pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    return HttpResponse(result.getvalue(), content_type='application/pdf')