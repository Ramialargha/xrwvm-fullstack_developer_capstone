# Uncomment the required imports before adding the code

# from django.shortcuts import render
# from django.http import HttpResponseRedirect, HttpResponse
# from django.contrib.auth.models import User
# from django.shortcuts import get_object_or_404, render, redirect
# from django.contrib.auth import logout
# from django.contrib import messages
# from datetime import datetime

from django.http import JsonResponse
from django.contrib.auth import login, authenticate
import logging
import json
from django.views.decorators.csrf import csrf_exempt
# from .populate import initiate


# Get an instance of a logger
logger = logging.getLogger(__name__)


# Create your views here.

# Create a `login_request` view to handle sign in request
@csrf_exempt
def login_user(request):
    # Get username and password from request.POST dictionary
    data = json.loads(request.body)
    username = data['userName']
    password = data['password']
    # Try to check if provide credential can be authenticated
    user = authenticate(username=username, password=password)
    data = {"userName": username}
    if user is not None:
        # If user is valid, call login method to login current user
        login(request, user)
        data = {"userName": username, "status": "Authenticated"}
    return JsonResponse(data)

# Create a `logout_request` view to handle sign out request
# def logout_request(request):
# ...

# Create a `registration` view to handle sign up request
# @csrf_exempt
# def registration(request):
# ...

# # Update the `get_dealerships` view to render the index page with
# a list of dealerships
# def get_dealerships(request):
# ...

# Create a `get_dealer_reviews` view to render the reviews of a dealer
# def get_dealer_reviews(request,dealer_id):
# ...

# Create a `get_dealer_details` view to render the dealer details
# def get_dealer_details(request, dealer_id):
# ...

# Create a `add_review` view to submit a review
# def add_review(request):
# ...

from django.contrib.auth import logout
from django.contrib.auth.models import User


@csrf_exempt
def logout_request(request):
    logout(request)
    return JsonResponse({"userName": ""})


@csrf_exempt
def registration(request):
    data = json.loads(request.body)
    username = data["userName"]
    password = data["password"]
    first_name = data["firstName"]
    last_name = data["lastName"]
    email = data["email"]
    if User.objects.filter(username=username).exists():
        return JsonResponse({"userName": username, "error": "Already Registered"})
    user = User.objects.create_user(username=username, first_name=first_name, last_name=last_name, password=password, email=email)
    login(request, user)
    return JsonResponse({"userName": username, "status": "Authenticated"})

from .populate import initiate
from .models import CarMake, CarModel


def get_cars(request):
    count = CarMake.objects.filter().count()
    if count == 0:
        initiate()
    car_models = CarModel.objects.select_related("car_make")
    cars = []
    for car_model in car_models:
        cars.append({"CarModel": car_model.name, "CarMake": car_model.car_make.name})
    return JsonResponse({"CarModels": cars})


def get_dealers(request, state=None):
    from pathlib import Path
    import json

    data_file = Path(__file__).resolve().parent.parent / "database" / "data" / "dealerships.json"

    try:
        with open(data_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        dealers = data["dealerships"]

        if state and state.lower() != "all":
            dealers = [
                dealer for dealer in dealers
                if dealer["state"].lower() == state.lower()
            ]

        return JsonResponse({
            "status": 200,
            "dealers": dealers
        })

    except Exception as error:
        return JsonResponse({
            "status": 500,
            "error": str(error)
        }, status=500)


def get_dealer_details(request, dealer_id):
    from pathlib import Path

    data_file = Path(__file__).resolve().parent.parent / "database" / "data" / "dealerships.json"

    try:
        with open(data_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        dealers = [
            dealer for dealer in data["dealerships"]
            if int(dealer["id"]) == int(dealer_id)
        ]

        return JsonResponse({
            "status": 200,
            "dealer": dealers
        })

    except Exception as error:
        return JsonResponse({"status": 500, "error": str(error)}, status=500)


def get_dealer_reviews(request, dealer_id):
    from pathlib import Path

    data_file = Path(__file__).resolve().parent.parent / "database" / "data" / "reviews.json"

    try:
        with open(data_file, "r", encoding="utf-8") as file:
            data = json.load(file)

        reviews = [
            review for review in data["reviews"]
            if int(review["dealership"]) == int(dealer_id)
        ]

        return JsonResponse({
            "status": 200,
            "reviews": reviews
        })

    except Exception as error:
        return JsonResponse({"status": 500, "error": str(error)}, status=500)


@csrf_exempt
def add_review(request):
    from pathlib import Path
    from django.http import JsonResponse

    if request.method != "POST":
        return JsonResponse({"status": 405, "error": "POST required"}, status=405)

    data_file = Path(__file__).resolve().parent.parent / "database" / "data" / "reviews.json"

    try:
        data = json.loads(request.body)
        with open(data_file, "r", encoding="utf-8") as file:
            reviews_data = json.load(file)

        reviews = reviews_data["reviews"]
        new_id = max((int(r["id"]) for r in reviews), default=0) + 1

        new_review = {
            "id": new_id,
            "name": data["name"],
            "dealership": int(data["dealership"]),
            "review": data["review"],
            "purchase": data["purchase"],
            "purchase_date": data["purchase_date"],
            "car_make": data["car_make"],
            "car_model": data["car_model"],
            "car_year": int(data["car_year"])
        }

        reviews.append(new_review)

        with open(data_file, "w", encoding="utf-8") as file:
            json.dump(reviews_data, file, indent=2, ensure_ascii=False)

        return JsonResponse({"status": 200, "review": new_review})

    except Exception as error:
        return JsonResponse({"status": 500, "error": str(error)}, status=500)
