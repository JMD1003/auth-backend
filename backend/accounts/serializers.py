from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()

class SignUpSerializer(serializers.ModelSerializer):
	password = serializers.CharField(
		write_only = True,
		required = True,
		validators = [validate_password],
	)

	password_confirm = serializers.CharField(
		write_only = True,
		required = True,
	)

	class Meta:
		model = User
		fields = ("email", "first_name", "last_name", "password", "password_confirm")

	def validate(self, attrs):
		if attrs["password"] != attrs["password_confirm"]:
			raise serializers.ValidationError({"password": "Passwords do not match."})
		return attrs

	def create(self, validated_data):
		validated_data.pop("password_confirm")
		user = User.objects.create_user(**validated_data)
		return user

class SignInSerializer(serializers.Serializer):
	email = serializers.EmailField(required = True)
	password = serializers.CharField(
		required = True,
		write_only = True,
	)

class UserProfileSerializer(serializers.ModelSerializer):
	full_name = serializers.ReadOnlyField()

	class Meta:
		model = User
		fields = ("id", "email", "first_name", "last_name", "full_name", "is_verified", "date_joined")
		read_only_fields = fields
