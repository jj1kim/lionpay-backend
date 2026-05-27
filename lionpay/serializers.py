from rest_framework import serializers

from .models import User, Transaction


class UserSerializer(serializers.ModelSerializer):
    """본인 또는 다른 사용자 정보. balance도 노출됨 (송금 대상 잔액 확인용)."""

    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'balance']


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['email', 'name', 'password']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class TransferSerializer(serializers.Serializer):
    to_user_id = serializers.IntegerField()
    amount = serializers.IntegerField(min_value=1)
    memo = serializers.CharField(max_length=200, required=False, allow_blank=True)


class TransactionSerializer(serializers.ModelSerializer):
    from_user_name = serializers.CharField(source='from_user.name', read_only=True)
    to_user_name = serializers.CharField(source='to_user.name', read_only=True)

    class Meta:
        model = Transaction
        fields = [
            'id', 'from_user', 'from_user_name',
            'to_user', 'to_user_name',
            'amount', 'memo', 'created_at',
        ]
