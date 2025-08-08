from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.http import HttpResponseForbidden
from .froms import StudentForm, SignupForm
from .models import Student


def home(request):
    return render(request, 'students/home.html')


def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            if user.email.startswith("teacher"):
                return redirect('student_list')
            else:
                return redirect('student_form')
    else:
        form = SignupForm()
    return render(request, 'students/signup.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.email.startswith("teacher"):
                return redirect('student_list')
            else:
                return redirect('student_form')
    else:
        form = AuthenticationForm()
    return render(request, 'students/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def student_form(request):
    student = Student.objects.filter(user=request.user).first()

    # Existing data → show as table
    if not request.user.email.startswith('teacher'):
        if student and request.method != 'POST':
            return render(request, 'students/student_profile.html', {'student': student})

    # Show form (first time or on POST/update)
    if student:
        form = StudentForm(request.POST or None, instance=student)
    else:
        form = StudentForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        new_student = form.save(commit=False)
        new_student.user = request.user
        new_student.save()
        return redirect('student_form')  # ⬅️ Redirects to view mode

    return render(request, 'students/student_form.html', {'form': form})


@login_required
def student_list(request):
    if not request.user.email.startswith("teacher"):
        return HttpResponseForbidden("Only teachers can view student list.")
    students = Student.objects.all()
    return render(request, 'students/student_list.html', {'students': students})


@login_required
def teacher_add_student(request):
    if not request.user.email.startswith("teacher"):
        return HttpResponseForbidden("Only teachers can add student records.")

    form = StudentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form})


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.user != student.user and not request.user.email.startswith("teacher"):
        return HttpResponseForbidden("You do not have permission to update this.")
    form = StudentForm(request.POST or None, instance=student)
    if request.method == 'POST' and form.is_valid():
        form.save()
        if request.user.email.startswith("teacher"):
            return redirect('student_list')
        else:
            return redirect('student_form')
    return render(request, 'students/student_form.html', {'form': form})


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if not request.user.email.startswith("teacher"):
        return HttpResponseForbidden("Only teachers can delete student records.")
    if request.method == 'POST':
        student.delete()
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})