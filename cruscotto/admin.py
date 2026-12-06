from django.contrib import admin

from .models import PagamentoF24, ProfiloFiscale, Versamento

admin.site.register(ProfiloFiscale)


class VersamentoInline(admin.TabularInline):
    model = Versamento
    extra = 0


@admin.register(PagamentoF24)
class PagamentoF24Admin(admin.ModelAdmin):
    list_display = ["data", "f24_nome", "quietanza_nome"]
    inlines = [VersamentoInline]
