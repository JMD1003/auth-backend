
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .email import send_verification_email
from .models import EmailVerificationToken
from .serializers import SignUpSerializer, SignInSerializer, UserProfileSerializer

User = get_user_model()

class SignUpView(APIView):
	permission_classes = [AllowAny]

	def post(self, request):
		serializer = SignUpSerializer(data = request.data)
		if not serializer.is_valid():
			return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)

		user = serializer.save()

		token_obj = EmailVerificationToken.objects.create(user = user)
		try:
			send_verification_email(user, token_obj.token)
		except Exception as exc:
			print(f"[Warning] Could not send verification email: {exc}")

		return Response(
			{
				"detail": (
					"Registration Successful."
					"Please check your email to verify your account."
				)
			},
			status = status.HTTP_201_CREATED,
		)

class VerifyEmailView(APIView):
	permission_classes = [AllowAny]

	def get(self, request, token):
		try:
			token_obj = EmailVerificationToken.objects.select_related("user").get(token = token)
		except EmailVerificationToken.DoesNotExist:
			return Response(
				{"detail": "Invalid verification link."},
				status = status.HTTP_400_BAD_REQUEST,
			)

		if token_obj.is_expired():
			token_obj.delete()
			return Response(
				{"detail": "Verification link has expired. Please sign up again."},
				status = status.HTTP_400_BAD_REQUEST,
			)

		user = token_obj.user
		user.is_active = True
		user.is_verified = True
		user.save(update_fields = ["is_active", "is_verified"])
		token_obj.delete()

		return Response (
			{"detail": "Email verified successfully. You can now sign in."},
			status = status.HTTP_200_OK
		)

class SignInView(APIView):
	premission_classes = [AllowAny]

	def post(self, request):
		serializer = SignInSerializer(data = request.data)
		if not serializer.is_valid():
			return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)

		email = serializer.validated_data["email"]
		password = serializer.validated_data["password"]

		try:
			user = User.objects.get(email = email)
		except User.DoesNotExist:
			return Response(
				{"detail": "Invalid email or password."},
				status = status.HTTP_401_UNAUTHORIZED,
			)

		if not user.check_password(password):
			return Response(
				{"detail": "Invalid email or password."},
				status = status.HTTP_401_UNAUTHORIZED,
			)

		if not user.is_active:
			return Response(
				{"detail": "Your account is disabled."},
				status = status.HTTP_403_FORBIDDEN,
			)

		if not user.is_verified:
			return Response(
				{"detail": "Please verify your account."},
				status = status.HTTP_403_FORBIDDEN,
			)

		refresh = RefreshToken.for_user(user)
		return Response(
			{
				"access": str(refresh.access_token),
				"refresh": str(refresh),
				"user": UserProfileSerializer(user).data,
			},
			status = status.HTTP_200_OK,
		)

class RefreshTokenView(APIView):
	permission_classes = [AllowAny]

	def post(self, request):
		refresh_token = request.data.get("refresh")
		if not refresh_token:
			return Response(
				{"detail": "Refresh toke is required"},
				status = status.HTTP_400_BAD_REQUEST,
			)

		try:
			refresh = RefreshToken(refresh_token)
			return Response(
				{"access": str(refresh.access_token)},
				status = status.HTTP_200_OK,
			)
		except Exception:
			return Response(
				{"detail": "Invalid or expired refresh token"},
				status = status.HTTP_401_UNAUTHORIZED,
			)

class UserProfileView(APIView):
	permission_classes = [IsAuthenticated]

	def get (self, request):
		return Response(UserProfileSerializer(request.user).data)

