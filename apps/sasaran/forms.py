from django import forms
from apps.sasaran.models import Balita


class BalitaCreateForm(forms.ModelForm):
    class Meta:
        model = Balita
        fields = [
            "keluarga",
            "nik",
            "nama_lengkap",
            "jenis_kelamin",
            "tanggal_lahir",
            "berat_lahir_kg",
            "panjang_lahir_cm",
            "memiliki_kms",
            "status_aktif",
        ]
        widgets = {
            "tanggal_lahir": forms.DateInput(attrs={"type": "date"}),
        }

    def clean_nik(self):
        nik = (self.cleaned_data.get("nik") or "").strip()
        if not nik.isdigit() or len(nik) != 16:
            raise forms.ValidationError("NIK harus 16 digit angka.")
        if Balita.objects.filter(nik=nik).exists():
            raise forms.ValidationError("NIK balita sudah terdaftar.")
        return nik

    def clean_nama_lengkap(self):
        nama = " ".join((self.cleaned_data.get("nama_lengkap") or "").split())
        if len(nama) < 2:
            raise forms.ValidationError("Nama lengkap minimal 2 karakter.")
        return nama