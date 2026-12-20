import uuid

from django.conf import settings
from django.db import models

INVALID_SESSION_KEY = uuid.UUID(int=0)


class Tenant(models.Model):
    name = models.CharField(max_length=255, unique=True)
    token = models.UUIDField(unique=True, default=uuid.uuid4, editable=False)
    owners = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="tenants")

    def __str__(self) -> str:
        return f"{self.name}"


class Project(models.Model):
    name = models.CharField(max_length=255)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)

    def __str__(self) -> str:
        return f"{self.tenant.name}: {self.name}"

    class Meta:
        unique_together = ("name", "tenant")


class Funnel(models.Model):
    name = models.CharField(max_length=255)
    project = models.ForeignKey(Project, on_delete=models.CASCADE)

    def __str__(self) -> str:
        return f"{self.project.name}: {self.name}"

    class Meta:
        unique_together = ("name", "project")


class Action(models.Model):
    name = models.CharField(max_length=255)
    funnel = models.ForeignKey(Funnel, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)

    def __str__(self) -> str:
        return f"{self.pk}: {self.funnel.name}: {self.name}"

    class Meta:
        unique_together = ("name", "funnel")
        ordering = ("funnel_id", "order", "pk")


class ActionCounter(models.Model):
    action = models.ForeignKey(Action, on_delete=models.CASCADE)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="action_counters",
    )
    session = models.ForeignKey(
        "Session",
        on_delete=models.CASCADE,
        related_name="action_counters",
    )
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.action.name}"

    class Meta:
        # ruff: noqa: RUF012
        indexes = [
            models.Index(fields=["action", "created"], name="idx_action_created"),
            models.Index(fields=["user", "created"], name="idx_user_created"),
            models.Index(fields=["created"], name="idx_created"),
        ]


class Session(models.Model):
    key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    referer = models.TextField(blank=True, default="")

    def __str__(self) -> str:
        return str(self.key)


class InvalidSession(Session):
    @classmethod
    def get_instance(cls):
        session, _ = Session.objects.get_or_create(
            key=INVALID_SESSION_KEY,
            defaults={"referer": ""},
        )
        invalid_session, _ = cls.objects.get_or_create(
            session_ptr=session,
            defaults={"key": session.key, "referer": session.referer},
        )
        return invalid_session
