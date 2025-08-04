from django.shortcuts import render, redirect
from .models import Expense
from .forms import ExpenseForm, RegisterForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.timezone import now

@login_required
def dashboard(request):
    expenses = Expense.objects.filter(user=request.user, date__month=now().month)
    total = sum(exp.amount for exp in expenses)
    categories = {}
    for exp in expenses:
        categories[exp.category] = categories.get(exp.category, 0) + exp.amount
    return render(request, 'tracker/dashboard.html', {'total': total, 'categories': categories})

@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user)
    return render(request, 'tracker/expense_list.html', {'expenses': expenses})

@login_required
def expense_create(request):
    form = ExpenseForm(request.POST or None)
    if form.is_valid():
        exp = form.save(commit=False)
        exp.user = request.user
        exp.save()
        return redirect('expense_list')
    return render(request, 'tracker/expense_form.html', {'form': form})

@login_required
def expense_edit(request, pk):
    exp = Expense.objects.get(pk=pk, user=request.user)
    form = ExpenseForm(request.POST or None, instance=exp)
    if form.is_valid():
        form.save()
        return redirect('expense_list')
    return render(request, 'tracker/expense_form.html', {'form': form})

@login_required
def expense_delete(request, pk):
    exp = Expense.objects.get(pk=pk, user=request.user)
    exp.delete()
    return redirect('expense_list')

def register_view(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('dashboard')
    return render(request, 'tracker/login_register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        user = authenticate(username=request.POST['username'], password=request.POST['password'])
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials")
    return render(request, 'tracker/login_register.html')

def logout_view(request):
    logout(request)
    return redirect('login')
