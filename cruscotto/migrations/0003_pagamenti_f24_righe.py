"""Gli allegati e la data passano dal singolo versamento al pagamento F24, che può avere più righe."""

import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


def crea_pagamenti(apps, schema_editor):
    Versamento = apps.get_model("cruscotto", "Versamento")
    PagamentoF24 = apps.get_model("cruscotto", "PagamentoF24")
    for v in Versamento.objects.all():
        pagamento = PagamentoF24.objects.create(
            data=v.data, f24=v.f24, f24_nome=v.f24_nome, quietanza=v.quietanza, quietanza_nome=v.quietanza_nome,
        )
        v.pagamento = pagamento
        v.save(update_fields=["pagamento"])


def ripristina(apps, schema_editor):
    Versamento = apps.get_model("cruscotto", "Versamento")
    for v in Versamento.objects.select_related("pagamento"):
        p = v.pagamento
        v.data, v.f24, v.f24_nome, v.quietanza, v.quietanza_nome = p.data, p.f24, p.f24_nome, p.quietanza, p.quietanza_nome
        v.save()


class Migration(migrations.Migration):

    dependencies = [
        ("cruscotto", "0002_versamenti_inail_allegati"),
    ]

    operations = [
        migrations.CreateModel(
            name="PagamentoF24",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("data", models.DateField(default=django.utils.timezone.localdate, verbose_name="data del pagamento")),
                ("f24", models.BinaryField(blank=True, null=True, verbose_name="F24")),
                ("f24_nome", models.CharField(blank=True, editable=False, max_length=200)),
                ("quietanza", models.BinaryField(blank=True, null=True)),
                ("quietanza_nome", models.CharField(blank=True, editable=False, max_length=200)),
            ],
            options={"verbose_name": "pagamento F24", "verbose_name_plural": "pagamenti F24", "ordering": ["-data", "-id"]},
        ),
        migrations.AddField(
            model_name="versamento",
            name="pagamento",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name="righe", to="cruscotto.pagamentof24"),
        ),
        migrations.RunPython(crea_pagamenti, ripristina),
        migrations.AlterField(
            model_name="versamento",
            name="pagamento",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="righe", to="cruscotto.pagamentof24"),
        ),
        migrations.RemoveField(model_name="versamento", name="data"),
        migrations.RemoveField(model_name="versamento", name="f24"),
        migrations.RemoveField(model_name="versamento", name="f24_nome"),
        migrations.RemoveField(model_name="versamento", name="quietanza"),
        migrations.RemoveField(model_name="versamento", name="quietanza_nome"),
        migrations.AlterModelOptions(name="versamento", options={"ordering": ["-pagamento__data", "id"], "verbose_name_plural": "versamenti"}),
        migrations.AlterField(
            model_name="versamento",
            name="tipo",
            field=models.CharField(choices=[
                ("imposta_saldo", "Imposta sostitutiva - saldo"), ("imposta_acconto", "Imposta sostitutiva - acconto"),
                ("contributi_fissi", "Contributi INPS - fissi"),
                ("contributi_eccedenza", "Contributi INPS - a percentuale (saldo o acconto)"),
                ("contributi_altri", "Altri contributi previdenziali obbligatori"), ("inail", "Premio INAIL"),
                ("camera_commercio", "Diritto annuale Camera di Commercio"), ("altro", "Altro (non entra nella stima)"),
            ], max_length=25),
        ),
    ]
