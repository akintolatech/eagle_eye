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
    photo = serializers.SerializerMethodField()
    email = serializers.CharField(source='user.email')
    ward = serializers.StringRelatedField(read_only=True)
    lga = serializers.StringRelatedField(read_only=True)


    class Meta:
        model = Profile
        fields = [
            'username',
            'photo'
            'email',
            'ward',
            'lga',
        ]


    def get_photo(self, obj):
        request = self.context.get("request")

        if obj.photo and hasattr(obj.photo, "url"):
            if request:
                return request.build_absolute_uri(obj.photo.url)

            return obj.photo.url

        return None