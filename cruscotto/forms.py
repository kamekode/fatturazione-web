from django import forms

from fatture.models import Incasso

from .models import PagamentoF24, ProfiloFiscale, Versamento

DATA = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
NUMERO = forms.NumberInput(attrs={"step": "any", "min": "0"})


class ProfiloFiscaleForm(forms.ModelForm):
    class Meta:
        model = ProfiloFiscale
        fields = [
            "codice_ateco", "coefficiente_redditivita", "aliquota_imposta", "anno_inizio_attivita",
            "gestione_previdenziale", "reddito_minimale", "contributi_fissi", "aliquota_contributi", "riduzione_contributiva",
        ]
        widgets = {
            "coefficiente_redditivita": NUMERO, "aliquota_imposta": NUMERO, "reddito_minimale": NUMERO,
            "contributi_fissi": NUMERO, "aliquota_contributi": NUMERO,
        }


MAX_ALLEGATO = 10 * 1024 * 1024
# Riconoscimento dal contenuto, non dal nome: PDF, PNG, JPEG.
FIRME = {b"%PDF-": "application/pdf", b"\x89PNG\r\n\x1a\n": "image/png", b"\xff\xd8\xff": "image/jpeg"}
ACCETTA = ".pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg"


def tipo_allegato(contenuto):
    return next((tipo for firma, tipo in FIRME.items() if bytes(contenuto).startswith(firma)), None)


class PagamentoF24Form(forms.ModelForm):
    allegato_f24 = forms.FileField(
        label="F24 (PDF o foto)", required=False, widget=forms.ClearableFileInput(attrs={"accept": ACCETTA}),
    )
    allegato_quietanza = forms.FileField(
        label="Quietanza (PDF o foto)", required=False, widget=forms.ClearableFileInput(attrs={"accept": ACCETTA}),
        help_text="Puoi aggiungerla anche dopo, modificando il pagamento.",
    )

    class Meta:
        model = PagamentoF24
        fields = ["data"]
        widgets = {"data": DATA}

    def _leggi(self, campo):
        file = self.cleaned_data.get(campo)
        if not file:
            return None
        if file.size > MAX_ALLEGATO:
            raise forms.ValidationError("File troppo grande (massimo 10 MB).")
        contenuto = file.read()
        if tipo_allegato(contenuto) is None:
            raise forms.ValidationError("Formato non accettato: carica un PDF, un PNG o un JPEG.")
        return file.name[-200:], contenuto

    def clean_allegato_f24(self):
        return self._leggi("allegato_f24")

    def clean_allegato_quietanza(self):
        return self._leggi("allegato_quietanza")

    def save(self, commit=True):
        pagamento = super().save(commit=False)
        for campo, attributo in (("allegato_f24", "f24"), ("allegato_quietanza", "quietanza")):
            if self.cleaned_data.get(campo):
                nome, contenuto = self.cleaned_data[campo]
                setattr(pagamento, attributo, contenuto)
                setattr(pagamento, f"{attributo}_nome", nome)
        if commit:
            pagamento.save()
        return pagamento


class VersamentoForm(forms.ModelForm):
    class Meta:
        model = Versamento
        fields = ["tipo", "anno_riferimento", "importo", "note"]
        widgets = {"importo": NUMERO, "anno_riferimento": forms.NumberInput(attrs={"min": "2000", "max": "2100"})}


# Le righe dello stesso F24 (es. saldo e primo acconto, INPS e Camera di Commercio).
RigheF24FormSet = forms.inlineformset_factory(
    PagamentoF24, Versamento, form=VersamentoForm, extra=0, can_delete=True, min_num=1, validate_min=True,
)


class IncassoForm(forms.ModelForm):
    class Meta:
        model = Incasso
        fields = ["data", "importo", "note"]
        widgets = {"data": DATA, "importo": NUMERO}
