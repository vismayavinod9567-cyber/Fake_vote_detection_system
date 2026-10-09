from django.shortcuts import render,redirect
from django.http import HttpResponse
from django.contrib.auth import login, logout, authenticate
from .forms import SignUpForm, LoginForm
from django.contrib import messages
from .models import Profile,Candidate,Vote
import random
from django.contrib.auth.decorators import login_required
# Create your views here.
import base64
from PIL import Image
from django.http import JsonResponse
import imagehash
import io
import face_recognition

import os
def verify_otp_view(request):
    if request.method == "GET":
        return render(request, "vote/verify_otp.html")

    # POST request → verify OTP
    entered_otp = request.POST.get("otp")
    session_otp = request.session.get("otp")
    mobile = request.session.get("mobile")

    # Check session first
    if not session_otp or not mobile:
        messages.error(request, "Session expired. Please request OTP again.")
        return redirect("login-mobile")

    # Check OTP
    if entered_otp != session_otp:
        messages.error(request, "Invalid OTP. Please try again.")
        return redirect("verify-otp")

    # OTP correct → login user
    try:
        profile = Profile.objects.get(mobile=mobile)
        user = profile.user
        login(request, user)
    except Profile.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect("login-mobile")

    # KEEP MOBILE IN SESSION FOR FACE VERIFY
    request.session["verified_mobile"] = mobile
    request.session.save()

    # CLEAR OTP FROM SESSION (but keep mobile)
    request.session.pop("otp", None)

    return redirect("vote")

def index(request):

    return render(request,"vote/home.html",{'signup_form': SignUpForm(),'signin_form': LoginForm()})
# def signin(request):

#     return render(request,"vote/signin.html",{'signin_form': LoginForm()})

@login_required(login_url='login_mobile')
def vote(request):
    return render(request,"vote/vote.html")

@login_required(login_url='login_mobile')
def candidate(request):
    
    candidates = Candidate.objects.select_related('party').all()
    return render(request, "vote/candidate.html", {"candidates": candidates})
@login_required(login_url='login_mobile')
def candidate_vote(request):
    profile = Profile.objects.get(user=request.user)

    if profile.has_voted:
        messages.error(request, "You have already voted.")
        return redirect("status")

    # face must be verified
    if not request.session.get("verified"):
        messages.error(request, "Verify your face first.")
        return redirect("start_verify")

    candidates = Candidate.objects.all()
    return render(request, "vote/candidate_select.html", {"candidates": candidates})


@login_required(login_url='login_mobile')
def candidate_detail(request, id):
    candidate = Candidate.objects.get(id=id)
    return render(request, "vote/candidate_detail.html", {"candidate": candidate})

@login_required(login_url='login_mobile')
def status(request):
    profile = Profile.objects.get(user=request.user)
    return render(request, "vote/status.html", {"profile": profile})
def admin(request):
      return render(request,"vote/admin.html")


def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log the user in after signup
            messages.success(request, "Signup successful!")
            return redirect('home')  # redirect to home page
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})



def logout_view(request):
    logout(request)
    return redirect('login_mobile')

def send_otp(mobile):
    otp = str(random.randint(100000, 999999))
    print("OTP:", otp)   # Here you integrate Twilio or SMS API
    return otp

def login_mobile_view(request):
    if request.method == 'POST':
        mobile = request.POST.get('mobile')

        # Check if mobile exists in Profile table
        try:
            profile = Profile.objects.get(mobile=mobile)
        except Profile.DoesNotExist:
            messages.error(request, "Mobile number not registered.")
            return redirect('login_mobile')

        # Generate OTP
        otp = str(random.randint(100000, 999999))

        # Store OTP in session
        request.session['otp'] = otp
        request.session['mobile'] = mobile

        # Dummy SMS print (replace with real SMS gateway)
        print("OTP for login:", otp)

        messages.success(request, "OTP sent to your registered mobile number.")
        return redirect('verify_otp')

    return render(request, 'vote/login_mobile.html')



@login_required(login_url='login_mobile')
def start_verify(request):

    # try:
    #     mobile = request.session.get("mobile")

    #     if mobile:
    #         profile = Profile.objects.get(mobile=mobile)
    #     else:
    #         profile = Profile.objects.get(user=request.user)

    # except Profile.DoesNotExist:
    #     messages.error(request, "Your profile is not found. Contact admin.")
    #     return redirect("vote")

    # # check voting status
    # if getattr(profile, "has_voted", False):
    #     messages.error(request, "You have already voted.")
    #     return redirect("status")

    # load webcam page
    return render(request, "vote/verify_face.html")


def images_are_similar(img1, img2):
    """Simple pixel-based comparison (works for MVP)."""
    img1 = img1.resize((120, 120)).convert('L')
    img2 = img2.resize((120, 120)).convert('L')
    diff = sum(abs(a - b) for a, b in zip(img1.getdata(), img2.getdata()))
    return diff < 60000  # sensitivity

@login_required(login_url='login_mobile')
def verify_face(request):
    if request.method == "POST":

        mobile = request.session.get("mobile")
        if not mobile:
            return JsonResponse({"match": False, "error": "Session expired"})

        profile = Profile.objects.get(mobile=mobile)

        # 🟦 Get captured image (base64)
        img_b64 = request.POST.get("image")
        img_b64 = img_b64.replace("data:image/png;base64,", "")
        img_bytes = base64.b64decode(img_b64)
        captured_img = Image.open(io.BytesIO(img_bytes))

        # 🟩 Load stored image
        stored_img = Image.open(profile.photo)

        # 🔍 Compare using perceptual hash
        match = images_are_similar_hash(captured_img, stored_img)

        if match:
            request.session["verified"] = True
            return JsonResponse({"match": True})
        else:
            return JsonResponse({"match": False})

    return JsonResponse({"error": "Invalid request"})

@login_required(login_url='login_mobile')
def submit_vote(request):
    if request.method == "POST":
        profile = Profile.objects.get(user=request.user)
        print(vars(profile),'33333333######')
        # ---- CHECK IF USER ALREADY VOTED ----
        if profile.has_voted:
            messages.error(request, "You have already voted.")
            return redirect("status")   # Stop execution here

        # ---- GET CANDIDATE ----
        candidate_id = request.POST.get("candidate")
        try:
            candidate = Candidate.objects.get(id=candidate_id)
        except Candidate.DoesNotExist:
            messages.error(request, "Invalid candidate selection.")
            return redirect("candidate")

        # ---- CREATE VOTE ----
        Vote.objects.create(
            user=request.user,
            candidate=candidate,
            full_name=profile.full_name,
            email=profile.email,
            phone=profile.mobile,
            department=profile.department
        )

        # ---- UPDATE PROFILE ----
        profile.has_voted = True
        profile.save()

        messages.success(request, "Your vote has been submitted.")
        return redirect("status")

    return redirect("candidate")

@login_required(login_url='login_mobile')
def candidate_select(request):
    candidates = Candidate.objects.select_related('party').all()
    return render(request, "vote/candidate_select.html", {"candidates": candidates})

@login_required(login_url='login_mobile')
def face_verify_process(request):

    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required"}, status=400)

    image_data = request.POST.get("image")

    if not image_data:
        return JsonResponse({"status": "error", "message": "No image received"}, status=400)

    # Remove base64 header if present
    if "," in image_data:
        image_data = image_data.split(",")[1]

    # Decode base64 to bytes
    decoded_image = base64.b64decode(image_data)

    # Convert to PIL then to numpy array
    img_bytes = io.BytesIO(decoded_image)
    captured_pil = Image.open(img_bytes)
    captured_img = face_recognition.load_image_file(img_bytes)

    # Get logged in mobile
    mobile = request.session.get("mobile")

    try:
        profile = Profile.objects.get(mobile=mobile)
    except Profile.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Profile not found"}, status=404)

    # Load stored image
    stored_img = face_recognition.load_image_file(profile.photo.path)

    # Get face encodings
    captured_encodings = face_recognition.face_encodings(captured_img)
    stored_encodings = face_recognition.face_encodings(stored_img)

    if len(captured_encodings) == 0:
        return JsonResponse({"status": "error", "message": "No face detected in captured image"}, status=400)

    if len(stored_encodings) == 0:
        return JsonResponse({"status": "error", "message": "No face in stored profile image"}, status=400)

    captured_encoding = captured_encodings[0]
    stored_encoding = stored_encodings[0]

    # Compare faces (tolerance=0.6 is default)
    result = face_recognition.compare_faces([stored_encoding], captured_encoding, tolerance=0.55)

    if result[0]:
        request.session["verified"] = True
        return JsonResponse({"status": "ok", "message": "face_match"})

    else:
        return JsonResponse({"status": "fail", "message": "face_not_match"})

@login_required(login_url='login_mobile')
def vote_now(request):
    if profile.has_voted:
        messages.error(request, "You have already voted.")
        return redirect("status")

    if not request.session.get("verified"):
        messages.error(request, "Please verify your face first.")
        return redirect("start_verify")

    candidates = Candidate.objects.all()
    return render(request, "vote/vote_now.html", {"candidates": candidates})