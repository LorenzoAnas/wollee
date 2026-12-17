from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('devices', '0002_device_broadcast_address_device_port_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='device',
            name='last_seen_online',
            field=models.DateTimeField(blank=True, help_text='Last time a status check found the device online', null=True),
        ),
    ]
