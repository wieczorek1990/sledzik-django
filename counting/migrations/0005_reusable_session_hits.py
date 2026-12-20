import uuid

from django.db import migrations, models
import django.db.models.deletion


def migrate_existing_sessions(apps, schema_editor):
    ActionCounter = apps.get_model("counting", "ActionCounter")
    Session = apps.get_model("counting", "Session")
    database = schema_editor.connection.alias

    for session in Session.objects.using(database).all().iterator():
        ActionCounter.objects.using(database).filter(
            pk=session.action_counter_id
        ).update(session_id=session.pk)
        Session.objects.using(database).filter(pk=session.pk).update(key=uuid.uuid4())

    counters_without_sessions = ActionCounter.objects.using(database).filter(
        session__isnull=True
    )
    for counter_id in counters_without_sessions.values_list("pk", flat=True).iterator():
        session = Session.objects.using(database).create(
            key=uuid.uuid4(), referer=""
        )
        ActionCounter.objects.using(database).filter(pk=counter_id).update(
            session_id=session.pk
        )


class Migration(migrations.Migration):
    dependencies = [("counting", "0004_merge_20261220_0705")]

    operations = [
        migrations.AddField(
            model_name="session",
            name="key",
            field=models.UUIDField(editable=False, null=True),
        ),
        migrations.AddField(
            model_name="actioncounter",
            name="session",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="action_counters",
                to="counting.session",
            ),
        ),
        migrations.RunPython(migrate_existing_sessions, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="actioncounter",
            name="session",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="action_counters",
                to="counting.session",
            ),
        ),
        migrations.AlterField(
            model_name="session",
            name="key",
            field=models.UUIDField(
                default=uuid.uuid4, editable=False, unique=True
            ),
        ),
        migrations.RemoveField(
            model_name="session",
            name="action_counter",
        ),
    ]