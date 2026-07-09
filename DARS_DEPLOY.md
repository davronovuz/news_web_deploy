# DARS: Loyihani serverga qo'yish (Docker + Nginx + Gunicorn)

Ketma-ket. Yuqoridan pastga bajaramiz. `.env` YO'Q.

---

## QADAM 1 — `requirements.txt` ga gunicorn qo'shamiz

`requirements.txt` faylini ochib, oxiriga bitta qator qo'shamiz:

```
gunicorn==23.0.0
```

To'liq fayl shunday bo'ladi:
```
asgiref==3.11.1
Django==5.2.15
django-jazzmin==3.0.4
django-modeltranslation==0.20.3
pillow==12.2.0
sqlparse==0.5.5
typing_extensions==4.16.0
gunicorn==23.0.0
```

> Gunicorn — Django'ni serverda ishlatadigan dastur (runserver o'rniga).

---

## QADAM 2 — `config/settings.py` ga bitta qator qo'shamiz

`STATIC_URL` turgan joyni topamiz:
```python
STATIC_URL = 'static/'
STATICFILES_DIRS=[
    BASE_DIR / 'static'
]
```

Uning tagiga `STATIC_ROOT` qo'shamiz:
```python
STATIC_URL = 'static/'
STATICFILES_DIRS=[
    BASE_DIR / 'static'
]
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

> `collectstatic` hamma CSS/JS/rasmni shu `staticfiles` papkaga yig'adi.
> Nginx keyin shu papkadan uzatadi. Boshqa hech narsa o'zgartirmaymiz.

---

## QADAM 3 — `Dockerfile` faylini yaratamiz

Loyiha asosiy papkasida `Dockerfile` nomli fayl yaratamiz:

```dockerfile
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# gettext -> tarjima, libjpeg/zlib -> rasm (Pillow), curl -> tekshirish
RUN apt-get update && apt-get install -y --no-install-recommends \
        gettext libjpeg62-turbo zlib1g curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN chmod +x /app/entrypoint.sh
RUN mkdir -p /app/staticfiles /app/media

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120"]
```

> Bu — loyihani konteynerga joylash retsepti: Python o'rnatadi, kutubxonalarni
> o'rnatadi, kodni ko'chiradi, oxirida gunicorn'ni ishga tushiradi.

---

## QADAM 4 — `entrypoint.sh` faylini yaratamiz

Loyiha asosiy papkasida `entrypoint.sh` yaratamiz:

```sh
#!/bin/sh
set -e

echo "==> Migratsiya..."
python manage.py migrate --noinput

echo "==> Tarjimalar..."
python manage.py compilemessages 2>/dev/null || echo "(compilemessages o'tkazildi)"

echo "==> Static yig'ish..."
python manage.py collectstatic --noinput --clear

echo "==> Ishga tushmoqda..."
exec "$@"
```

> Konteyner har ishga tushganda AVTOMATIK: migratsiya + tarjima + collectstatic.
> Qo'lda hech narsa qilmaymiz.

---

## QADAM 5 — `nginx/default.conf` faylini yaratamiz

Avval `nginx` nomli papka, ichida `default.conf` fayl yaratamiz:

```nginx
upstream django {
    server web:8000;
}

server {
    listen 80;
    server_name _;

    client_max_body_size 20M;

    location /static/ {
        alias /app/staticfiles/;
    }

    location /media/ {
        alias /app/media/;
    }

    location / {
        proxy_pass http://django;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

> Nginx — old darvoza. `/static/` va `/media/` ni o'zi uzatadi,
> qolgan hammasini gunicorn (django) ga uzatadi.

---

## QADAM 6 — `docker-compose.yml` faylini yaratamiz

Loyiha asosiy papkasida `docker-compose.yml` yaratamiz:

```yaml
services:
  web:
    build: .
    restart: unless-stopped
    volumes:
      - ./db.sqlite3:/app/db.sqlite3
      - ./media:/app/media
      - static_volume:/app/staticfiles
    expose:
      - "8000"

  nginx:
    image: nginx:1.27-alpine
    restart: unless-stopped
    depends_on:
      - web
    ports:
      - "${WEB_PORT:-80}:80"
    volumes:
      - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
      - static_volume:/app/staticfiles:ro
      - ./media:/app/media:ro

volumes:
  static_volume:
```

> Bu ikki dasturni bitta buyruq bilan boshqaradi: `web` (gunicorn) va `nginx`.
> `db.sqlite3` va `media` host'da saqlanadi — o'chmaydi.

---

## QADAM 7 — Ishga tushiramiz

Serverda (Docker o'rnatilgan bo'lsin) loyiha papkasida:

```bash
docker compose up -d --build
```

Brauzerda:
```
http://SERVER_IP          -> sayt
http://SERVER_IP/admin    -> admin
```

Admin foydalanuvchi (bir marta):
```bash
docker compose exec web python manage.py createsuperuser
```

---

## QADAM 8 — Bir serverda ko'p o'quvchi

Har kim boshqa PORT va boshqa NOM beradi (fayl tahrirlanmaydi):

```bash
WEB_PORT=8080 docker compose -p ali up -d --build
```

| O'quvchi | Buyruq | Manzil |
|----------|--------|--------|
| Ali  | `WEB_PORT=8080 docker compose -p ali up -d --build`  | `http://SERVER_IP:8080` |
| Vali | `WEB_PORT=8000 docker compose -p vali up -d --build` | `http://SERVER_IP:8000` |

> `WEB_PORT` — port, `-p ali` — nom. Ikkalasi har kimda boshqacha bo'lsin.

---

## Kerakli buyruqlar

```bash
docker compose logs -f                          # loglar
docker compose down                             # to'xtatish
docker compose up -d --build                    # yangilab qayta ishga tushirish
docker compose exec web python manage.py ...    # istalgan django buyrug'i
```
