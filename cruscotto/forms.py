from django import forms

from fatture.models import Incasso

from .models import ProfiloFiscale, Versamento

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


class VersamentoForm(forms.ModelForm):
    allegato_f24 = forms.FileField(
        label="F24 (PDF o foto)", required=False, widget=forms.ClearableFileInput(attrs={"accept": ACCETTA}),
    )
    allegato_quietanza = forms.FileField(
        label="Quietanza (PDF o foto)", required=False, widget=forms.ClearableFileInput(attrs={"accept": ACCETTA}),
        help_text="Puoi aggiungerla anche dopo, modificando il versamento.",
    )

    class Meta:
        model = Versamento
        fields = ["data", "tipo", "anno_riferimento", "importo", "note"]
        widgets = {"data": DATA, "importo": NUMERO}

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
        versamento = super().save(commit=False)
        for campo, attributo in (("allegato_f24", "f24"), ("allegato_quietanza", "quietanza")):
            if self.cleaned_data.get(campo):
                nome, contenuto = self.cleaned_data[campo]
                setattr(versamento, attributo, contenuto)
                setattr(versamento, f"{attributo}_nome", nome)
        if commit:
            versamento.save()
        return versamento


class IncassoForm(forms.ModelForm):
    class Meta:
        model = Incasso
        fields = ["data", "importo", "note"]
        widgets = {"data": DATA, "importo": NUMERO}
