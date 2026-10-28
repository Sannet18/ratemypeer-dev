from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(['GET'])

def get_reviews(request):
    reviews = [{
        "id": 1,
        "rating": 5,
        "comment": "Great teammate!"
        },
        {
            "id": 2,
            "rating": 4,
            "comment": "Good work, but could improve on communication."
        }
    ]
    return Response(reviews)