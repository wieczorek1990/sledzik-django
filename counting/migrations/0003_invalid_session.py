import uuid

from django.db import migrations, models
import django.db.models.deletion


INVALID_SESSION_KEY = uuid.UUID(int=0)


def create_invalid_session(apps, schema_editor):
    ActionCounter = apps.get_model("counting", "ActionCounter")
    InvalidSession = apps.get_model("counting", "InvalidSession")
    Session = apps.get_model("counting", "Session")
    database = schema_editor.connection.alias

    session, _ = Session.objects.using(database).get_or_create(
        key=INVALID_SESSION_KEY,
        defaults={"referer": ""},
    )
    InvalidSession.objects.using(database).get_or_create(
        session_ptr=session,
        defaults={"key": session.key, "referer": session.referer},
    )
    ActionCounter.objects.using(database).filter(session__isnull=True).update(
        session_id=session.pk
    )


class Migration(migrations.Migration):
    dependencies = [("counting", "0002_action_order")]

    operations = [
        migrations.CreateModel(
            name="Session",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "key",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        unique=True,
                    ),
                ),
                ("referer", models.TextField(blank=True, default="")),
            ],
        ),
        migrations.CreateModel(
            name="InvalidSession",
            fields=[
                (
                    "session_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        serialize=False,
                        to="counting.session",
                    ),
                ),
            ],
            bases=("counting.session",),
        ),
        migrations.AddField(
            model_name="actioncounter",
            name="session",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="action_counters",
                to="counting.session",
            ),
        ),
        migrations.RunPython(create_invalid_session, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="actioncounter",
            name="session",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="action_counters",
                to="counting.session",
            ),
        ),
        migrations.AddIndex(
            model_name="actioncounter",
            index=models.Index(
                fields=["action", "created"], name="idx_action_created"
            ),
        ),
        migrations.AddIndex(
            model_name="actioncounter",
            index=models.Index(
                fields=["user", "created"], name="idx_user_created"
            ),
        ),
        migrations.AddIndex(
            model_name="actioncounter",
            index=models.Index(fields=["created"], name="idx_created"),
        ),
    ]