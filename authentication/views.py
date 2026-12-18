from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import *

def home(request):
    return render(request, 'applications/index.html')

# Login to the site using username and password. If the username does not exist, display an error message. 
# If the password is incorrect, display an error message. If the login is successful, redirect to the applications
# page. 

def login_page(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Check if a user with the provided username exists
        if not User.objects.filter(username=username).exists():
            # Display an error message if the username does not exist
            messages.error(request, 'Invalid Username')
            return redirect('applications:login')
        
        user = authenticate(username=username, password=password)
        
        if user is None:
            # Display an error message if authentication fails (invalid password)
            messages.error(request, "Invalid Password")
            return redirect('applications:login')
        else:
            login(request, user)
    return redirect('applications:applications')
    
    return render(request, 'applications/login.html')

# Define a view function for the registration page
def register_page(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Check if a user with the provided username already exists
        user = User.objects.filter(username=username)
        
        if user.exists():
            # Display an information message if the username is taken
            messages.info(request, "Username already taken!")
            return redirect('applications:register')
        
        # Create a new User object with the provided information
        user = User.objects.create_user(
            first_name=first_name,
            last_name=last_name,
            username=username
        )
        
        # Set the user's password and save the user object
        user.set_password(password)
        user_created = user.save()
        #login(request, user)
        
        # Display an information message indicating successful account creation
        messages.info(request, "Account created Successfully!")
        return redirect('applications:register_page')
    
    return render(request, 'applications/register.html')

def logout_page(request):
    # Log out the user and redirect to the login page
    from django.contrib.auth import logout
    logout(request)
    return redirect('applications:login')