from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from apps.layanan.models import JadwalPosyandu
from apps.pemeriksaan.forms import PemeriksaanBalitaCreateForm
from apps.pemeriksaan.models import PemeriksaanBalita
from .forms import BalitaCreateForm
from .models import Balita, IbuHamil


@login_required
def peserta_list_page(request):
    q = (request.GET.get("q") or "").strip()

    balita_qs = Balita.objects.select_related("keluarga").order_by("nama_lengkap")
    bumil_qs = IbuHamil.objects.select_related("keluarga").order_by("nama_lengkap")

    if q:
        balita_qs = balita_qs.filter(
            Q(nama_lengkap__icontains=q) | Q(nik__icontains=q)
        )
        bumil_qs = bumil_qs.filter(
            Q(nama_lengkap__icontains=q) | Q(nik__icontains=q)
        )

    peserta_list = []
    for b in balita_qs:
        peserta_list.append(
            {
                "jenis": "balita",
                "pk": b.pk,
                "nama_lengkap": b.nama_lengkap,
                "nik": b.nik,
            }
        )
    for h in bumil_qs:
        peserta_list.append(
            {
                "jenis": "ibu_hamil",
                "pk": h.pk,
                "nama_lengkap": h.nama_lengkap,
                "nik": h.nik,
            }
        )

    return render(
        request,
        "posyandu/peserta_list.html",
        {
            "peserta_list": peserta_list,
            "q": q,
        },
    )


@login_required
def peserta_detail_page(request, jenis, pk):
    riwayat_pemeriksaan = []

    if jenis == "balita":
        obj = get_object_or_404(Balita.objects.select_related("keluarga"), pk=pk)
        label_jenis = "Balita"
        riwayat_pemeriksaan = (
            PemeriksaanBalita.objects.filter(balita=obj)
            .select_related("jadwal", "dicatat_oleh")
            .order_by("-jadwal__tanggal", "-id")
        )
    elif jenis == "ibu_hamil":
        obj = get_object_or_404(IbuHamil.objects.select_related("keluarga"), pk=pk)
        label_jenis = "Ibu Hamil"
    else:
        raise Http404("Jenis peserta tidak valid.")

    return render(
        request,
        "posyandu/peserta_detail.html",
        {
            "peserta": obj,
            "jenis": jenis,
            "label_jenis": label_jenis,
            "riwayat_pemeriksaan": riwayat_pemeriksaan,
        },
    )


@login_required
def peserta_tambah_page(request):
    if request.method == "POST":
        form = BalitaCreateForm(request.POST)
        if form.is_valid():
            balita = form.save()
            messages.success(
                request,
                f"Peserta {balita.nama_lengkap} berhasil ditambahkan.",
            )
            return redirect("peserta-detail-page", jenis="balita", pk=balita.pk)
        messages.error(request, "Periksa kembali isian form peserta.")
    else:
        form = BalitaCreateForm()

    return render(
        request,
        "posyandu/peserta_form.html",
        {
            "form": form,
            "judul_halaman": "Tambah Peserta Balita",
        },
    )


@login_required
def pemeriksaan_tambah_page(request, pk):
    balita = get_object_or_404(Balita.objects.select_related("keluarga"), pk=pk)

    if request.method == "POST":
        form = PemeriksaanBalitaCreateForm(request.POST)
        if form.is_valid():
            pemeriksaan = form.save(commit=False)
            pemeriksaan.balita = balita
            pemeriksaan.dicatat_oleh = request.user
            pemeriksaan.save()
            messages.success(request, "Pemeriksaan balita berhasil disimpan.")
            return redirect("peserta-detail-page", jenis="balita", pk=balita.pk)
        messages.error(request, "Periksa kembali isian form pemeriksaan.")
    else:
        jadwal_terbaru = JadwalPosyandu.objects.order_by("-id").first()
        initial = {"jadwal": jadwal_terbaru} if jadwal_terbaru else {}
        form = PemeriksaanBalitaCreateForm(initial=initial)

    return render(
        request,
        "posyandu/pemeriksaan_form.html",
        {
            "form": form,
            "balita": balita,
            "judul_halaman": f"Catat Pemeriksaan — {balita.nama_lengkap}",
        },
    )