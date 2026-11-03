from django.db import IntegrityError, transaction
from django.utils import timezone
from django.core.cache import cache
from django.contrib.auth.password_validation import validate_password
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import User
from .models import EmailVerification, PasswordReset, PasswordChangeNotice
from .serializers import RegisterSerializer, LoginSerializer, UpdateUserSerializer, validate_strong_password
import hashlib
import secrets
from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail

# gpt thiis first batch from AI

def ban_user(user):
    with transaction.atomic():
        user.status = 'banned'
        user.save(update_fields=['status'])

        Token.objects.filter(user=user).delete()
        # if we decide to implement this, The frontend needs to handle a 401 response by clearing its stored authentication information and redirecting the user to login.
        
def digest(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def send_verification(user):
    code = f'{secrets.randbelow(1000000):06d}'
    EmailVerification.objects.filter(user=user, used_at__isnull=True).update(used_at=timezone.now())
    EmailVerification.objects.create(user=user, code_hash=digest(code), expires_at=timezone.now() + timedelta(minutes=15), attempts=0, created_at=timezone.now())
    send_mail('Verify your Rate My Peer email', f'Your verification code is {code}. It expires in 15 minutes.', settings.DEFAULT_FROM_EMAIL, [user.email])


def send_recovery(user):
    token = secrets.token_urlsafe(32)
    PasswordReset.objects.create(user=user, token_hash=digest(token), expires_at=timezone.now() + timedelta(hours=1), created_at=timezone.now())
    send_mail('Rate My Peer password recovery', f'Username: {user.username}\nReset token: {token}', settings.DEFAULT_FROM_EMAIL, [user.email])


def send_change_notice(user):
    token = secrets.token_urlsafe(32)
    PasswordChangeNotice.objects.create(user=user, token_hash=digest(token), expires_at=timezone.now() + timedelta(days=2), created_at=timezone.now())
    send_mail('Your Rate My Peer password was changed', f'If you did not make this change, use the deny action with this token: {token}', settings.DEFAULT_FROM_EMAIL, [user.email])


def public_user(user, include_status=True):
    data = {'id': str(user.id), 'firstName': user.first_name, 'lastName': user.last_name, 'username': user.username, 'email': user.email, 'emailVerified': user.email_verified_at is not None, 'profilePhotoUrl': user.profile_photo_url}
    if include_status:
        data['status'] = user.status
    return data


def limited(request, label, limit=5, window=3600):
    ident = request.META.get('REMOTE_ADDR', 'unknown')
    key = f'rmp:{label}:{ident}'
    if cache.add(key, 1, window):
        return False
    try:
        return cache.incr(key) > limit
    except ValueError:
        cache.set(key, 1, window)
        return False


def create_user(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    a = serializer.validated_data
    if User.objects.filter(username__iexact=a['username']).exists() or User.objects.filter(email__iexact=a['email']).exists():
        return Response({'detail': 'Username or email already exists.'}, status=409)
    
    try:
        with transaction.atomic():
            user = User.objects.create_user(username=a['username'], email=a['email'], password=a['password'], first_name=a['first_name'], last_name=a['last_name'], terms_accepted_at=timezone.now())
            send_verification(user)
            
    except IntegrityError:
        return Response({'detail': 'Username or email already exists.'}, status=409)
    return Response(public_user(user, include_status=False), status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_email(request):
    
    if limited(request, 'verify', 10):
        return Response({'detail': 'Too many attempts.'}, status=429)
    email, code = request.data.get('email'), request.data.get('code')
    
    if not isinstance(email, str) or not isinstance(code, str) or not code:
        return Response({'detail': 'Email and code are required.'}, status=400)
    user = User.objects.filter(email__iexact=email).first()
    
    if user is None:
        return Response({'detail': 'Account not found.'}, status=404)
    item = EmailVerification.objects.filter(user=user, used_at__isnull=True).order_by('-created_at').first()
    
    if not item or item.expires_at <= timezone.now() or item.attempts >= 5:
        return Response({'detail': 'Code expired or invalid.'}, status=400)
    item.attempts += 1
    item.save(update_fields=['attempts'])
    
    if digest(code) != item.code_hash:
        return Response({'detail': 'Code expired or invalid.'}, status=400)
    now = timezone.now()
    item.used_at = now
    item.save(update_fields=['used_at'])
    user.email_verified_at = now
    user.save(update_fields=['email_verified_at'])
    
    return Response(public_user(user, include_status=False), status=200)


@api_view(['POST'])
@permission_classes([AllowAny])
def resend_verification(request):
    
    if limited(request, 'resend', 5):
        return Response({'detail': 'Too many requests.'}, status=429)
    email = request.data.get('email')
    
    if isinstance(email, str):
        user = User.objects.filter(email__iexact=email, email_verified_at__isnull=True).first()
        
        if user:
            send_verification(user)
    return Response(status=204)



# @api_view(["POST"])
# @permission_classes([AllowAny])
# def login_user(request):
#     # This function is a placeholder for the login functionality.
#     # You can implement the login logic here using Django's authentication system.
#     serializer = LoginSerializer(data=request.data)
#     serializer.is_valid(raise_exception=True)
#     if limited(request, 'login', 10, 900):
#         return Response({'detail': 'Too many login attempts.'}, status=429)
#     a = serializer.validated_data
#     user = User.objects.filter(email__iexact=a['email']).first()
#     if not user or not user.check_password(a['password']):
#         return Response({'detail': 'Invalid credentials.'}, status=401)
#     if user.status != 'active' or user.email_verified_at is None:
#         return Response({'detail': 'Account banned or email not verified.'}, status=403)
#     token, _ = Token.objects.get_or_create(user=user)
#     return Response({'token': token.key, 'user': public_user(user)}, status=200)
    
    
@api_view(["POST"])
@permission_classes([AllowAny])
def login_user(request):
    # This function is a placeholder for the login functionality.
        # You can implement the login logic here using Django's authentication system.
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    if limited(request, "login", 10, 900):
        return Response(
            {"detail": "Too many login attempts."},
            status=429
        )

    a = serializer.validated_data
    user = User.objects.filter(
        email__iexact=a["email"]
    ).first()

    if not user or not user.check_password(a["password"]):
        return Response(
            {"detail": "Invalid credentials."},
            status=401
        )

    if user.status != "active" or user.email_verified_at is None:
        return Response(
            {"detail": "Account banned or email not verified."},
            status=403
        )

    token, _ = Token.objects.get_or_create(user=user)

    return Response({
        "authToken": token.key,
        "user": public_user(user)
    }, status=200)   
    
    
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_user(request):
    # This function is a placeholder for the logout functionality.
    # You can implement the logout logic here using Django's authentication system.
    request.auth.delete()
    return Response(status=204)


def current_user(request):
    user = request.user
    if request.method == 'GET':
        return Response(public_user(user))
    # get user
    
    if request.method == 'DELETE':
        password = request.data.get('password')
        
        
        if not isinstance(password, str) or not user.check_password(password):
            return Response({'detail': 'Password confirmation required.'}, status=401)
        with transaction.atomic():
            Token.objects.filter(user=user).delete()
            user.delete()
        return Response(status=204)
    # delete user
    
    serializer = UpdateUserSerializer(data=request.data, context={'request': request}, partial=True)
    serializer.is_valid(raise_exception=True)
    a = serializer.validated_data
    
    
    
    print("PATCH request data:", request.data)
    print("Validated field names:", list(a.keys()))

    if ('email' in a or 'password' in a) and not user.check_password(a.get('currentPassword', '')):
        return Response({'detail': 'Incorrect current password.'}, status=403)
    if ('username' in a and User.objects.filter(username__iexact=a['username']).exclude(pk=user.pk).exists()) or ('email' in a and User.objects.filter(email__iexact=a['email']).exclude(pk=user.pk).exists()):
        return Response({'detail': 'Username or email already exists.'}, status=409)
    changed_password = 'password' in a
    email_changed = 'email' in a and a['email'].lower() != user.email.lower()
    with transaction.atomic():
        for field, model_field in [('first_name', 'first_name'), ('last_name', 'last_name'), ('username', 'username'), ('email', 'email')]:
            if field in a:
                setattr(user, model_field, a[field])
        if email_changed:
            user.email_verified_at = None
        if changed_password:
            user.set_password(a['password'])
        user.updated_at = timezone.now()
        try:
            user.save()
        except IntegrityError:
            return Response({'detail': 'Username or email already exists.'}, status=409)
        if changed_password:
            Token.objects.filter(user=user).delete()
            send_change_notice(user)
        if email_changed:
            send_verification(user)
    return Response(public_user(user), status=200)
    # update user
    
    
  
@api_view(['GET'])
@permission_classes([AllowAny])
def list_users(request):
    try:
        limit = int(request.query_params.get('limit', 20))
        skip = int(request.query_params.get('skip', 0))
        if not 1 <= limit <= 100 or skip < 0:
            raise ValueError
    except (ValueError, TypeError):
        return Response({'detail': 'Invalid pagination.'}, status=400)
    
    sort = request.query_params.get('sortBy', 'username:asc')
    fields = {'username': 'username', 'firstName': 'first_name', 'lastName': 'last_name'}
    name, sep, direction = sort.partition(':')
    
    if not sep or name not in fields or direction not in ('asc', 'desc'):
        return Response({'detail': 'Invalid sortBy.'}, status=400)
    qs = User.objects.filter(status='active')
    search = request.query_params.get('search', '').strip()
    
    if search:
        from django.db.models import Q
        qs = qs.filter(Q(username__icontains=search) | Q(first_name__icontains=search) | Q(last_name__icontains=search))
    qs = qs.order_by(('-' if direction == 'desc' else '') + fields[name], 'id')[skip:skip + limit]
    return Response([{'id': str(u.id), 'firstName': u.first_name, 'lastName': u.last_name, 'username': u.username, 'profilePhotoUrl': u.profile_photo_url} for u in qs]) 


@api_view(['POST'])
@permission_classes([AllowAny])
def recovery(request):
    if limited(request, 'recovery', 5):
        return Response({'detail': 'Too many requests.'}, status=429)
    email = request.data.get('email')
    if isinstance(email, str):
        user = User.objects.filter(email__iexact=email, email_verified_at__isnull=False).first()
        if user:
            send_recovery(user)
    return Response(status=204)



@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):
    token = request.data.get('token')
    password = request.data.get('newPassword')
    confirm = request.data.get('confirmPassword')
    
    if not all(isinstance(v, str) and v for v in (token, password, confirm)) or password != confirm:
        return Response({'detail': 'Invalid request or password mismatch.'}, status=400)
    
    item = PasswordReset.objects.select_related('user').filter(token_hash=digest(token), used_at__isnull=True, expires_at__gt=timezone.now()).first()
    
    if item is None:
        return Response({'detail': 'Invalid or expired token.'}, status=404)
    try:
        validate_strong_password(password, {'firstName': item.user.first_name, 'lastName': item.user.last_name, 'username': item.user.username, 'email': item.user.email})
    except Exception as exc:
        return Response({'detail': str(exc)}, status=400)
    with transaction.atomic():
        user = item.user
        user.set_password(password)
        user.save(update_fields=['password'])
        item.used_at = timezone.now()
        item.save(update_fields=['used_at'])
        Token.objects.filter(user=user).delete()
        send_change_notice(user)
    return Response(status=204)



@api_view(['POST'])
@permission_classes([AllowAny])
def password_change_action(request, token):
    action = request.data.get('action')
    if action not in ('confirm', 'deny'):
        return Response({'detail': 'Action must be confirm or deny.'}, status=400)
    item = PasswordChangeNotice.objects.select_related('user').filter(token_hash=digest(token), resolved_at__isnull=True, expires_at__gt=timezone.now()).first()
    
    if not item:
        return Response({'detail': 'Invalid or expired token.'}, status=404)
    item.action = action
    item.resolved_at = timezone.now()
    item.save(update_fields=['action', 'resolved_at'])
    
    if action == 'deny':
        Token.objects.filter(user=item.user).delete()
        # No dedicated 'locked' status exists in the current user_status enum.
        # Invalidate the password so recovery is required; do not ban the user.
        item.user.set_unusable_password()
        item.user.save(update_fields=['password'])
    return Response({'message': 'Password change response recorded.'})



@api_view(["GET", "POST", "PATCH", "DELETE"])
@permission_classes([AllowAny])
def user_endpoint(request):

    # POST /api/user - Register
    if request.method == "POST":
        return create_user(request)

    # GET, PATCH, DELETE require authentication
    if not request.user or not request.user.is_authenticated:
        return Response(
            {"detail": "Authentication credentials were not provided."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    # GET /api/user - Retrieve account
    # PATCH /api/user - Update account
    # DELETE /api/user - Delete account
    return current_user(request)
