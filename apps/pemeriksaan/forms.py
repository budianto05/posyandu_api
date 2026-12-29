from django import forms
from apps.pemeriksaan.models import PemeriksaanBalita


class PemeriksaanBalitaCreateForm(forms.ModelForm):
    class Meta:
        model = PemeriksaanBalita
        fields = [
            "jadwal",
            "usia_bulan",
            "berat_badan_kg",
            "tinggi_badan_cm",
            "lingkar_kepala_cm",
            "lila_cm",
            "status_ntob",
            "catatan_kader",
        ]
        widgets = {
            "catatan_kader": forms.Textarea(attrs={"rows": 2}),
        }

    def clean_usia_bulan(self):
        usia = self.cleaned_data["usia_bulan"]
        if usia < 0 or usia > 72:
            raise forms.ValidationError("Usia balita harus antara 0–72 bulan.")
        return usia

    def clean_berat_badan_kg(self):
        bb = self.cleaned_data["berat_badan_kg"]
        if bb is not None and (bb <= 0 or bb > 40):
            raise forms.ValidationError("Berat badan harus > 0 dan <= 40 kg.")
        return bb

    def clean_tinggi_badan_cm(self):
        tb = self.cleaned_data["tinggi_badan_cm"]
        if tb is not None and (tb <= 30 or tb > 140):
            raise forms.ValidationError("Tinggi badan harus antara 30–140 cm.")
        return tb