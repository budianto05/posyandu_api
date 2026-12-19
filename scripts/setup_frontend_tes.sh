#!/usr/bin/env bash
set -euo pipefail

mkdir -p static/css templates/auth templates/posyandu

cat <<'CSS' > static/css/posyandu.css
:root {
  --color-primary: #4E7A66;
  --color-primary-hover: #3F6453;
  --color-accent: #C87D65;
  --color-bg: #F7F5F0;
  --color-surface: #FFFFFF;
  --color-border: #DDD8CE;
  --color-text: #2C302E;
  --color-muted: #636966;

  --badge-n-bg: #E6F2EC;
  --badge-n-text: #2F664D;
  --badge-t-bg: #F9EFE4;
  --badge-t-text: #8C5327;
  --badge-o-bg: #ECEBE7;
  --badge-o-text: #575B58;
  --badge-b-bg: #E6EEF5;
  --badge-b-text: #355C7D;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  background-color: var(--color-bg);
  color: var(--color-text);
  line-height: 1.5;
  font-size: 15px;
}

.navbar {
  background-color: var(--color-primary);
  color: #FFFFFF;
  border-bottom: 3px solid var(--color-accent);
  padding: 12px 24px;
}

.navbar-inner {
  max-width: 1080px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.brand {
  font-weight: 700;
  font-size: 17px;
  color: #FFFFFF;
  text-decoration: none;
}

.brand span {
  display: block;
  font-size: 12px;
  font-weight: 400;
  opacity: 0.9;
}

.nav-links { display: flex; align-items: center; gap: 16px; }

.nav-links a {
  color: #FFFFFF;
  text-decoration: none;
  font-size: 14px;
  padding: 6px 10px;
  border-radius: 6px;
}

.nav-links a:hover { background-color: var(--color-primary-hover); }

.container { max-width: 1080px; margin: 24px auto; padding: 0 20px; }

.card {
  background-color: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
}

.card-title { font-size: 16px; font-weight: 600; margin-bottom: 12px; }

.btn {
  display: inline-block;
  padding: 9px 16px;
  border-radius: 6px;
  border: 1px solid transparent;
  font-size: 14px;
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
}

.btn-primary { background-color: var(--color-primary); color: #FFFFFF; }
.btn-primary:hover { background-color: var(--color-primary-hover); }
.btn-accent { background-color: var(--color-accent); color: #FFFFFF; }

.stat-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  background-color: var(--color-surface);
  border: 1px solid var(--color-border);
  border-top: 3px solid var(--color-primary);
  border-radius: 8px;
  padding: 16px;
}

.stat-card.accent { border-top-color: var(--color-accent); }
.stat-label { font-size: 13px; color: var(--color-muted); margin-bottom: 4px; }
.stat-value { font-size: 28px; font-weight: 700; }

.badge { display: inline-block; padding: 3px 9px; border-radius: 4px; font-size: 12px; font-weight: 600; }
.badge-n { background-color: var(--badge-n-bg); color: var(--badge-n-text); }
.badge-t { background-color: var(--badge-t-bg); color: var(--badge-t-text); }
.badge-o { background-color: var(--badge-o-bg); color: var(--badge-o-text); }
.badge-b { background-color: var(--badge-b-bg); color: var(--badge-b-text); }

.footer {
  max-width: 1080px;
  margin: 32px auto 24px;
  padding: 0 20px;
  font-size: 13px;
  color: var(--color-muted);
  text-align: center;
}

@media print {
  body { background-color: #FFFFFF; }
  .navbar, .no-print, .footer { display: none !important; }
  .container { margin: 0; padding: 0; max-width: 100%; }
  .card { border: none; padding: 0; }
}
CSS

cat <<'HTML' > templates/base.html
{% load static %}
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{% block title %}Posyandu Mekar Sari{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'css/posyandu.css' %}">
</head>
<body>
  <header class="navbar no-print">
    <div class="navbar-inner">
      <a href="/" class="brand">
        Posyandu Mekar Sari
        <span>Dusun Mekar Sari, Desa Teniga, Kec. Tanjung</span>
      </a>
      <nav class="nav-links">
        <a href="/">Beranda</a>
        <a href="/admin/">Admin</a>
      </nav>
    </div>
  </header>

  <main class="container">
    {% block content %}{% endblock %}
  </main>

  <footer class="footer no-print">
    Pemerintah Kabupaten Lombok Utara · Kecamatan Tanjung · Desa Teniga · Dusun Mekar Sari
  </footer>
</body>
</html>
HTML

cat <<'HTML' > templates/posyandu/dashboard.html
{% extends "base.html" %}

{% block title %}Beranda - Posyandu Mekar Sari{% endblock %}

{% block content %}
  <div class="stat-grid">
    <div class="stat-card">
      <div class="stat-label">S · Seluruh Balita</div>
      <div class="stat-value">2</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">K · Punya KMS</div>
      <div class="stat-value">2</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">D · Datang & Ditimbang</div>
      <div class="stat-value">2</div>
    </div>
    <div class="stat-card accent">
      <div class="stat-label">N · Naik Berat Badan</div>
      <div class="stat-value">2</div>
    </div>
  </div>

  <div class="card">
    <div class="card-title">Status Tampilan</div>
    <p>Halaman tes <strong>Posyandu Mekar Sari</strong> memakai warna alami solid tanpa gradasi dan tanpa animasi.</p>
    <p style="margin-top: 12px;">
      <span class="badge badge-n">N · Naik</span>
      <span class="badge badge-t">T · Tetap</span>
      <span class="badge badge-o">O · Tidak Hadir</span>
      <span class="badge badge-b">B · Baru</span>
    </p>
  </div>
{% endblock %}
HTML

python3 - <<'PY'
from pathlib import Path

urls_path = Path("config/urls.py")
text = urls_path.read_text(encoding="utf-8")

if "TemplateView" not in text:
    text = "from django.views.generic import TemplateView\n" + text

if 'template_name="posyandu/dashboard.html"' not in text:
    target = "urlpatterns = ["
    if target in text:
        insertion = (
            'urlpatterns = [\n'
            '    path("", TemplateView.as_view(template_name="posyandu/dashboard.html"), name="home"),'
        )
        text = text.replace(target, insertion, 1)

urls_path.write_text(text, encoding="utf-8")
PY

docker compose restart web
echo "Selesai. Buka http://localhost:8000/"
