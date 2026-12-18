from django.conf.locale import el
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, Http404, HttpResponseRedirect
from django.views import generic
from django.views.generic.list import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Post
from .forms import NewApplication, NewApplicationFormSet
from django.shortcuts import render

# Create your views here.
def index(request):
    return render(request, "applications/index.html", {})


class Apps(LoginRequiredMixin,ListView):
    # Get application data from database
    model = Post
    paginate_by = 50
    template_name = "applications/apps.html"
    context_object_name = "applications"

    def get_queryset(self):
        #user = User.objects.filter(user=self.request.user)
        return Post.objects.all().filter(user=self.request.user).order_by("-posted_date")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["applications"] = Post.objects.all().filter(user=self.request.user).order_by("-posted_date")
        context["formset"] = NewApplicationFormSet(self.request.POST or None, queryset=self.get_queryset())
        return context

    def post(self, request, *args, **kwargs):
        self.object_list = self.get_queryset()
        context = self.get_context_data()
        formset = context['formset']

        if formset.is_valid():
            formset.save(commit=False)  # Save the formset without committing to the database yet
            for form in formset:
                if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                    application = form.save(commit=False)
                    application.user = request.user  # Set the user for each application
                    application.save()  # Save the application to the database
            # Yay it worked and saved, redirect somewhere
            return HttpResponseRedirect('applications')  # Redirect to the applications page after successful submission
        
        # If the formset is invalid, re-render the template to show errors
        return self.render_to_response(context)

def newapp(request):
    if request.method == "POST":
        #submit the application data
        form = NewApplication(request.POST)
        if form.is_valid():
            # Process the form data and save it to the database
            application = Post(
                user=request.user,
                application_date=form.cleaned_data["application_date"],
                status=form.cleaned_data["status"],
                position=form.cleaned_data["position"],
                min_salary=form.cleaned_data["min_salary"],
                max_salary=form.cleaned_data["max_salary"],
                contact_name=form.cleaned_data["contact_name"],
                contact_phone=form.cleaned_data["contact_phone"],
                company_location=form.cleaned_data["company_location"],
                company_name=form.cleaned_data["company_name"],
                resume=form.cleaned_data["resume"]
            )
            application.save()
            return HttpResponseRedirect("/applications")  # Redirect to the applications page after successful submission
        else:
            # If the form is not valid, render the form with error messages
            context = {}
            context['form'] = form
            return render(request, "applications/newapp.html", context)
    else:
        context = {}
        context['form'] = NewApplication()
        return render(request, "applications/newapp.html", context)

def edit_post(request, id):
    post = get_object_or_404(Post, id=id)

    if request.method == "POST":
        form = NewApplication(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect("/applications")  # Redirect to the applications page after successful submission
    else:
        form = NewApplication(instance=post)

    context = {'form': form}
    return render(request, "applications/edit_post.html", context)

def delete_post(request, id):
    post = get_object_or_404(Post, id=id)

    if request.method == "POST":
        post.delete()
        return HttpResponseRedirect("/applications")  # Redirect to the applications page after successful deletion

    context = {'post': post}
    return render(request, "applications/delete_post.html", context)