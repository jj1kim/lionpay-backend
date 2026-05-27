from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """email 기반 사용자 매니저 — Django 기본 username 자리를 email이 대신함."""

    def create_user(self, email, name, password=None, **extra):
        if not email:
            raise ValueError('email이 필요합니다.')
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        return self.create_user(email, name, password, **extra)


class User(AbstractUser):
    """
    멋사 동아리원 = 송금 가능한 지갑.
    가입 시 1000 LionCoin이 자동 충전됨 (balance default).
    """
    username = None  # username 비활성. email이 USERNAME_FIELD.
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=50)
    balance = models.PositiveIntegerField(default=1000)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    objects = UserManager()

    def __str__(self):
        return f'{self.name} ({self.email})'


class Transaction(models.Model):
    """송금 기록 — 한 transfer 당 한 row."""
    from_user = models.ForeignKey(
        User, related_name='sent_transactions', on_delete=models.PROTECT
    )
    to_user = models.ForeignKey(
        User, related_name='received_transactions', on_delete=models.PROTECT
    )
    amount = models.PositiveIntegerField()
    memo = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.from_user.name} → {self.to_user.name}: {self.amount}'
