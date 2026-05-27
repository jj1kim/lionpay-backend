from django.contrib.auth import authenticate
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, Transaction
from .serializers import (
    UserSerializer,
    SignupSerializer,
    TransferSerializer,
    TransactionSerializer,
)


def _issue_tokens(user):
    refresh = RefreshToken.for_user(user)
    return {
        'user': UserSerializer(user).data,
        'access': str(refresh.access_token),
        'refresh': str(refresh),
    }


class SignupView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(_issue_tokens(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        user = authenticate(request, email=email, password=password)
        if user is None:
            return Response(
                {'detail': '이메일 또는 비밀번호가 잘못되었습니다.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(_issue_tokens(user))


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class UserDetailView(APIView):
    def get(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {'detail': '사용자를 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(UserSerializer(user).data)


class UserListView(APIView):
    """송금 대상 검색 — q 쿼리(email/name 부분 일치). 자기 자신은 제외."""

    def get(self, request):
        q = request.query_params.get('q', '').strip()
        qs = User.objects.exclude(pk=request.user.pk)
        if q:
            qs = qs.filter(Q(email__icontains=q) | Q(name__icontains=q))
        qs = qs[:20]
        return Response(UserSerializer(qs, many=True).data)


class TransferView(APIView):
    """
    송금 처리. 본인 잔액에서 amount만큼 빼서 상대에게 더한다.

    한 명이 정상 입력으로 송금하면 정상 작동한다. 단, 두 송금이 시간적으로 겹칠 때
    시스템 총합이 깨질 수 있다 — 자세한 원인은 이 함수의 동작을 직접 따라가보자.
    """

    def post(self, request):
        serializer = TransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        to_user_id = data['to_user_id']
        amount = data['amount']
        memo = data.get('memo', '')

        if to_user_id == request.user.pk:
            return Response(
                {'detail': '자기 자신에게는 송금할 수 없습니다.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            to_user = User.objects.get(pk=to_user_id)
        except User.DoesNotExist:
            return Response(
                {'detail': '받을 사용자를 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # 본인 정보를 DB에서 다시 읽어 잔액을 확인한다.
        from_user = User.objects.get(pk=request.user.pk)

        if from_user.balance < amount:
            return Response(
                {'detail': '잔액이 부족합니다.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 두 사용자의 잔액을 갱신.
        from_user.balance -= amount
        to_user.balance += amount
        from_user.save()
        to_user.save()

        tx = Transaction.objects.create(
            from_user=from_user,
            to_user=to_user,
            amount=amount,
            memo=memo,
        )
        return Response(TransactionSerializer(tx).data, status=status.HTTP_201_CREATED)


class TransactionListView(APIView):
    """내가 보낸 + 받은 거래 내역."""

    def get(self, request):
        qs = Transaction.objects.filter(
            Q(from_user=request.user) | Q(to_user=request.user)
        )[:100]
        return Response(TransactionSerializer(qs, many=True).data)
