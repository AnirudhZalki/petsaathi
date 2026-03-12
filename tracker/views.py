from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .forms import PetForm, FinderReportForm
import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Pet, FinderReport
from django.db.models import Q

# API Key will be provided by environment
apiKey = ""

def get_ai_assistance(pet_name, medical_notes):
    """Uses Gemini to provide emergency care advice to the finder"""
    system_prompt = "You are a professional veterinarian assistant. Provide 3 short, bulleted emergency care tips for someone who just found a lost pet. Base it on the pet's medical notes if provided."
    user_query = f"I found a pet named {pet_name}. Medical notes: {medical_notes}. What should I do first?"

    payload = {
        "contents": [{"parts": [{"text": user_query}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]}
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key={apiKey}"

    try:
        response = requests.post(url, json=payload, timeout=10)
        result = response.json()
        return result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', "")
    except Exception:
        return "Keep the pet calm, check for injuries, and wait for the owner to respond."


def public_profile(request, public_id):
    pet = get_object_or_404(Pet, public_id=public_id)

    # Increment Scan Analytics
    if request.method == 'GET':
        pet.scan_count += 1
        pet.save()

    ai_advice = ""
    if request.method == 'POST':
        report = FinderReport.objects.create(
            pet=pet,
            finder_name=request.POST.get('finder_name'),
            finder_contact=request.POST.get('finder_contact'),
            message=request.POST.get('message'),
            lat=request.POST.get('lat'),
            lng=request.POST.get('lng')
        )
        # Generate AI Advice for the finder instantly
        report.ai_advice = get_ai_assistance(pet.name, pet.medical_notes)
        report.save()
        ai_advice = report.ai_advice
        messages.success(request, "Report sent! Please read the emergency care advice below.")

    return render(request, 'public_profile.html', {'pet': pet, 'ai_advice': ai_advice})


@login_required
def dashboard(request):
    # Get initial list of user's pets
    pets_list = Pet.objects.filter(owner=request.user)

    # ACTIVATING SEARCH OPTION
    query = request.GET.get('q')
    if query:
        # This filters the list based on name or breed matching the search term
        pets_list = pets_list.filter(Q(name__icontains=query) | Q(breed__icontains=query))

    # Recent reports across all owner's pets
    recent_reports = FinderReport.objects.filter(pet__owner=request.user).order_by('-timestamp')[:5]

    # Analytics
    total_scans = sum(p.scan_count for p in pets_list)

    return render(request, 'dashboard.html', {
        'pets': pets_list,
        'total_scans': total_scans,
        'recent_reports': recent_reports,
        'search_query': query
    })

def home(request):
    return render(request, 'home.html')


def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created! You can now login.")
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def add_pet(request):
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save(commit=False)
            pet.owner = request.user
            pet.save()
            messages.success(request, "Pet registered successfully!")
            return redirect('dashboard')
    else:
        form = PetForm()
    return render(request, 'pet_form.html', {'form': form, 'title': 'Register New Pet'})


@login_required
def toggle_lost_status(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    pet.is_lost = not pet.is_lost
    pet.save()
    status = "LOST" if pet.is_lost else "SAFE"
    messages.info(request, f"{pet.name} is now marked as {status}.")
    return redirect('dashboard')


def public_profile(request, public_id):
    pet = get_object_or_404(Pet, public_id=public_id)

    # Increment scan count on every scan (GET request)
    if request.method == 'GET':
        pet.scan_count += 1
        pet.save()

    ai_advice = ""
    if request.method == 'POST':
        # ONLY allow reports if the pet is currently in "Lost Mode"
        if pet.is_lost:
            # Safely extract GPS data (handle empty strings from JS)
            lat = request.POST.get('lat')
            lng = request.POST.get('lng')

            # Capture form data with fallbacks to ensure fields are truly optional
            finder_name = request.POST.get('finder_name', 'Anonymous Finder')
            finder_contact = request.POST.get('finder_contact', 'No contact provided')
            message = request.POST.get('message', 'No additional details provided.')
            location_text = request.POST.get('location_text', 'Location reported via scan')

            # Create the report
            report = FinderReport.objects.create(
                pet=pet,
                finder_name=finder_name if finder_name.strip() else 'Anonymous Finder',
                finder_contact=finder_contact if finder_contact.strip() else 'No contact provided',
                message=message if message.strip() else 'No additional details provided.',
                lat=lat if lat and lat.strip() else None,
                lng=lng if lng and lng.strip() else None,
                location_text=location_text if location_text.strip() else 'Location reported'
            )

            # Trigger AI Advice
            report.ai_advice = get_ai_assistance(pet.name, pet.medical_notes)
            report.save()
            ai_advice = report.ai_advice

            messages.success(request, "Report submitted successfully! The owner is being notified.")
        else:
            # If pet is safe, don't process the report and inform the user
            messages.info(request, "This pet is currently marked as safe. No report was submitted.")

    return render(request, 'public_profile.html', {
        'pet': pet,
        'ai_advice': ai_advice
    })


@login_required
def view_reports(request, pk):
    # Explicitly fetch the pet and all its related reports
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    reports = pet.reports.all().order_by('-timestamp')

    return render(request, 'view_reports.html', {
        'pet': pet,
        'reports': reports
    })