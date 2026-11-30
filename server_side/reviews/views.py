from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from accounts.models import User
from .models import Review, ReviewVersion, Report, ReportAppeal
from .serializers import ReviewInputSerializer
from .models import AllowedKeyword
from notifications.services import notify_moderators


def review_json(review, user):
    return {'id': str(review.id), 'revieweeId': str(review.reviewee_id), 'rating': review.rating,
            'keywords': review.keywords or [], 'message': review.message, 'createdAt': review.created_at.isoformat().replace('+00:00', 'Z'), 
            'updatedAt': review.updated_at.isoformat().replace('+00:00', 'Z'), 'edited': review.edited, 
            'mine': bool(user and user.is_authenticated and review.reviewer_id == user.id)}


def report_json(report):
    return {'id': str(report.id), 'targetType': 'review' if report.review_id else 'account',
            'targetId': str(report.review_id or report.reported_user_id), 'reporterId': str(report.reporter_id) if report.reporter_id else None, 
            'reason': report.reason, 'status': report.status, 'moderatorReasoning': report.moderator_reasoning, 'appealUsed': ReportAppeal.objects.filter(report=report).exists()}


@api_view(['GET'])
@permission_classes([AllowAny])
def get_reviews(request):
    try:
        limit = int(request.query_params.get('limit', 20))
        skip = int(request.query_params.get('skip', 0))
        
        if not 1 <= limit <= 100 or skip < 0:
            raise ValueError
        
    except (ValueError, TypeError):
        return Response({'detail': 'Invalid pagination.'}, status=400)
    
    sort = request.query_params.get('sortBy', 'createdAt:desc')
    fields = {'createdAt': 'created_at', 'updatedAt': 'updated_at', 'rating': 'rating'}
    
    name, sep, direction = sort.partition(':')
    
    if not sep or name not in fields or direction not in ('asc', 'desc'):
        return Response({'detail': 'Invalid sortBy.'}, status=400)
    
    qs = Review.objects.filter(deleted_at__isnull=True)
    
    if 'revieweeId' in request.query_params:
        try:
            uid = int(request.query_params['revieweeId'])
            if uid < 1:
                raise ValueError
        except ValueError:
            return Response({'detail': 'Invalid revieweeId.'}, status=400)
        
        if not User.objects.filter(pk=uid).exists():
            return Response({'detail': 'User not found.'}, status=404)
        
        qs = qs.filter(reviewee_id=uid)
    qs = qs.order_by(('-' if direction == 'desc' else '') + fields[name], 'id')[skip:skip + limit]
    
    return Response([review_json(r, request.user) for r in qs])



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_review(request):
    if request.user.email_verified_at is None or request.user.status != 'active':
        return Response({'detail': 'Verified, active account required.'}, status=403)
    
    serializer = ReviewInputSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    a = serializer.validated_data
    
    if a['reviewee_id'] == request.user.id:
        return Response({'detail': 'You cannot review yourself.'}, status=400)
    
    if not User.objects.filter(pk=a['reviewee_id']).exists():
        return Response({'detail': 'Reviewee does not exist.'}, status=400)
    
    now = timezone.now()
    review = Review.objects.create(reviewee_id=a['reviewee_id'], reviewer=request.user, rating=a['rating'], 
                                   keywords=a.get('keywords', []), message=a['message'], edited=False, created_at=now, updated_at=now)
    
    return Response(review_json(review, request.user), status=201)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def review_detail(request, review_id):
    review = Review.objects.filter(pk=review_id, deleted_at__isnull=True).first()
    
    if not review:
        return Response({'detail': 'Review not found.'}, status=404)
    
    if review.reviewer_id != request.user.id:
        return Response({'detail': 'Only the review owner can modify it.'}, status=403)
    
    if request.method == 'DELETE':
        review.deleted_at = timezone.now()
        review.save(update_fields=['deleted_at'])
        return Response(status=204)
    # deleting a review
    
    if request.user.email_verified_at is None or request.user.status != 'active':
        return Response({'detail': 'Verified, active account required.'}, status=403)
    
    serializer = ReviewInputSerializer(data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    a = serializer.validated_data
    
    if 'reviewee_id' in a:
        return Response({'detail': 'Cannot change reviewee.'}, status=400)
    
    if not any(k in a for k in ('rating', 'keywords', 'message')):
        return Response({'detail': 'No review fields supplied.'}, status=400)
    
    with transaction.atomic():
        for field in ('rating', 'keywords', 'message'):
            if field in a:
                setattr(review, field, a[field])

        review.edited = True
        review.updated_at = timezone.now()
        review.save(
            update_fields=[
                'rating',
                'keywords',
                'message',
                'edited',
                'updated_at'
            ]
    )
        
    return Response(review_json(review, request.user))


@api_view(['GET'])
@permission_classes([AllowAny])
def review_history(request, review_id):
    review = Review.objects.filter(pk=review_id, deleted_at__isnull=True).first()
    
    if not review:
        return Response({'detail': 'Review not found.'}, status=404)
    
    return Response([{'rating': v.rating, 'keywords': v.keywords or [], 'message': v.message, 'savedAt': v.saved_at.isoformat().replace('+00:00', 'Z')} for v in ReviewVersion.objects.filter(review=review).order_by('saved_at')])


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def report_review(request, review_id):
    review = Review.objects.filter(pk=review_id, deleted_at__isnull=True).first()
    
    if not review:
        return Response({'detail': 'Review not found.'}, status=404)
    
    reason = request.data.get('reason')
    
    if not isinstance(reason, str) or not reason.strip():
        return Response({'detail': 'Non-empty reason required.'}, status=400)
    
    if Report.objects.filter(reporter=request.user, review=review).exists():
        return Response({'detail': 'Already reported by you.'}, status=409)
    try:
        with transaction.atomic():
            report = Report.objects.create(
                reporter=request.user,
                review=review,
                reason=reason.strip(),
                status="pending",
                created_at=timezone.now()
            )

            notify_moderators(
                notification_type="report_submitted",
                message=f"A new review report #{report.id} requires moderation.",
                report_id=report.id
            )

    except IntegrityError:
        return Response(
            {"detail": "Already reported by you."},
            status=409
        )
    
    return Response(report_json(report), status=201)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def report_user(request, user_id):
    user = User.objects.filter(pk=user_id).first()
    
    if not user:
        return Response({'detail': 'User not found.'}, status=404)
    
    reason = request.data.get('reason')
    
    if not isinstance(reason, str) or not reason.strip():
        return Response({'detail': 'Non-empty reason required.'}, status=400)
    
    if not Review.objects.filter(reviewee=user, deleted_at__isnull=True).exists():
        return Response({'detail': 'Account has no reviews.'}, status=422)
    
    if Report.objects.filter(reporter=request.user, reported_user=user).exists():
        return Response({'detail': 'Already reported by you.'}, status=409)
    try:
        with transaction.atomic():
            report = Report.objects.create(
                reporter=request.user,
                reported_user=user,
                reason=reason.strip(),
                status="pending",
                created_at=timezone.now()
            )

            notify_moderators(
                notification_type="report_submitted",
                message=f"A new account report #{report.id} requires moderation.",
                report_id=report.id
            )

    except IntegrityError:
        return Response(
            {"detail": "Already reported by you."},
            status=409
        )
    
    return Response(report_json(report), status=201)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_keywords(request):
    keywords = AllowedKeyword.objects.order_by('label').values_list(
        'label',
        flat=True
    )

    return Response({
        'keywords': list(keywords)
    }, status=200)