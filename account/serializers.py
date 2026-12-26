from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from account.models import Profile


class LoginSerializer(TokenObtainPairSerializer):

    username_field = 'username'

    def validate(self, attrs):
        data = super().validate(attrs)

        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'email': self.user.email,
            'first_name': self.user.first_name,
            'last_name': self.user.last_name,
        }

        return data




class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    email = serializers.EmailField(
        source='user.email',
        read_only=True
    )

    photo = serializers.SerializerMethodField()

    ward = serializers.StringRelatedField(read_only=True)
    lga = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Profile
        fields = [
            'username',
            'photo',
            'email',
            'ward',
            'lga',
        ]

    def get_photo(self, obj):
        request = self.context.get('request')

        if obj.photo and hasattr(obj.photo, 'url'):
            if request:
                return request.build_absolute_uri(obj.photo.url)

            return obj.photo.url

        return None
