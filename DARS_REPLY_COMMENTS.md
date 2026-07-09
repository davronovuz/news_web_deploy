# VIDEO DARS QO'LLANMASI
# Izohga javob yozish (Reply / ichma-ich kommentlar)

---

## Darsga kirish (o'quvchilarga tushuntirish)

Hozir bizda oddiy izohlar bor: hamma izoh bitta ustunda, ketma-ket.
Instagram, YouTube, Telegram'ni eslang — u yerda izohga **javob** yozish
mumkin va javoblar asl izohning **tagida, ichkarilab** chiqadi.

Savol: buning uchun nechta yangi jadval kerak? Javob: **NOLTA!**
Kerak bo'lgani — bor jadvalga bitta ustun. Izoh o'zi qaysi izohga javob
ekanligini "eslab qolsa" bo'ldi.

Bu yangi tushuncha: **modelning o'z-o'ziga bog'lanishi** (self-referencing
ForeignKey). Xuddi odamdagi kabi: har bir odamning otasi ham odam.

---

## 1-qadam. Model — bitta maydon (interactions/models.py)

`Comment` modeliga qo'shamiz:

```python
class Comment(models.Model):
    article    = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    author     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body       = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    # YANGI: qaysi izohga javob ekanligi
    parent     = models.ForeignKey('self', on_delete=models.CASCADE,
                                   null=True, blank=True, related_name='replies')
```

Har bir qismini tushuntiring:

| Qism | Ma'nosi |
|---|---|
| `'self'` | Boshqa modelga emas, O'ZIGA bog'lanadi. Izoh → izohga ishora qiladi |
| `null=True, blank=True` | parent bo'sh bo'lishi mumkin. Bo'sh = oddiy (ota) izoh, to'lgan = javob |
| `related_name='replies'` | Teskari tomondan o'qish nomi: `izoh.replies.all()` — "shu izohning javoblari" |
| `on_delete=models.CASCADE` | Ota izoh o'chsa, javoblari ham o'chadi (javob egasiz qolmasin) |

Doskada rasm chizing (yoki aytib bering):

```
Izoh #1  "Zo'r maqola!"        parent = None   <- ota izoh
Izoh #2  "Menga ham yoqdi"     parent = 1      <- #1 ga javob
Izoh #3  "Yangilik kutamiz"    parent = None   <- ota izoh
Izoh #4  "Men ham qo'shilaman" parent = 1      <- #1 ga javob
```

## 2-qadam. Migratsiya

```bash
python manage.py makemigrations interactions
python manage.py migrate
```

Savol tug'iladi: eski izohlar nima bo'ladi? `null=True` bo'lgani uchun
hech narsa — ularning `parent`i bo'sh qoladi, ya'ni hammasi ota izoh.

## 3-qadam. View (news/views.py, detail_page)

Ikkita kichik o'zgarish.

**Birinchi:** ro'yxatga faqat OTA izohlarni olamiz — javoblar alohida
chiqmasin, ular otasining tagida chiqadi:

```python
comments = Comment.objects.filter(article=article, parent__isnull=True)
```

`parent__isnull=True` — "parent maydoni bo'sh bo'lganlar". Ikki pastki
chiziqqa e'tibor: `parent__isnull` (Django lookup sintaksisi).

**Ikkinchi:** POST kelganda formada `parent_id` bor-yo'qligini tekshiramiz:

```python
if request.method == 'POST' and request.user.is_authenticated:
    body = request.POST.get('body')
    parent_id = request.POST.get('parent_id')  # javob bo'lsa keladi, bo'lmasa None
    if body:
        Comment.objects.create(
            article=article,
            body=body,
            author=request.user,
            parent_id=parent_id or None
        )
        return redirect('detail', slug=article.slug)
```

Ikkita nozik joyni tushuntiring:
- `parent_id=...` — `parent=...` emas! Djangoda har ForeignKey'ning `_id`
  "egizag'i" bor. Obyektni qidirib o'tirmasdan raqamning o'zini yozamiz.
- `parent_id or None` — forma bo'sh satr `''` yuborsa, bazaga `None`
  yozilsin (bo'sh satr xato beradi).

**Bonus (UX tuzatish):** avval `redirect('home')` edi — izoh yozgan odam
bosh sahifaga uchib ketardi. Endi `redirect('detail', slug=article.slug)` —
o'z izohini darhol ko'radi. O'quvchilarga: "kichik detal, lekin foydalanuvchi
uchun katta farq".

## 4-qadam. Shablon (templates/single-page.html)

Eski ro'yxat o'rniga:

```html
<h6>Barcha izohlar</h6>
{% for c in comments %}
    <div style="border:1px solid #ddd; padding:10px; margin:10px 0;">
        <b>{{ c.author }}</b>: {{ c.body }}

        <!-- Shu izohning javoblari — ichkariga surilgan -->
        {% for r in c.replies.all %}
            <div style="margin-left:40px; border-left:3px solid #007bff; padding:5px 10px; margin-top:5px;">
                <b>{{ r.author }}</b> &#8618; {{ r.body }}
            </div>
        {% endfor %}

        <!-- Javob yozish formasi: parent_id YASHIRIN maydonda ketadi -->
        {% if request.user.is_authenticated %}
            <form method="POST" style="margin-top:5px;">
                {% csrf_token %}
                <input type="hidden" name="parent_id" value="{{ c.id }}">
                <input type="text" name="body" placeholder="Javob yozish...">
                <button type="submit">Javob</button>
            </form>
        {% endif %}
    </div>
{% empty %}
    <p>Hozircha izohlar yo'q</p>
{% endfor %}

<!-- Yangi (ota) izoh formasi: parent_id YO'Q -->
<form method="POST">
    {% csrf_token %}
    <textarea name="body"></textarea>
    <button type="submit">Yuborish</button>
</form>
```

Uchta muhim g'oyani ta'kidlang:

1. **`c.replies.all`** — modeldagi `related_name='replies'` shu yerda
   ishlayapti. Hech qanday qo'shimcha query yozmadik, Django o'zi topadi.

2. **`<input type="hidden" name="parent_id" value="{{ c.id }}">`** — butun
   sirning kaliti shu qator! Ikkala forma ham bitta view'ga boradi. Farq
   faqat: javob formasida yashirin `parent_id` bor, asosiy formada yo'q.
   View shunga qarab ota izohmi yo javobmi — o'zi hal qiladi.

3. **`margin-left:40px`** — "ichma-ichlik" aslida shunchaki chapdan surish.
   Hech qanday sehr yo'q.

## 5-qadam. Test (videoda jonli)

1. Ikkita brauzer oching (biri oddiy, biri incognito) — ikki xil user bilan
   kiring
2. 1-user maqolaga izoh yozadi
3. 2-user o'sha izohning tagidagi "Javob" formasidan javob yozadi
4. Javob ko'k chiziq bilan ichkarilab chiqdi — tayyor!
5. Adminni ham ko'rsating: Comment jadvalida yangi yozuvning `parent`
   maydoni to'lgan

## Xatolar lug'ati (o'quvchilar yozadigan xatolar)

| Xato / belgi | Sabab |
|---|---|
| Javob alohida izoh bo'lib chiqyapti | View'da `parent__isnull=True` filtri unutilgan |
| `invalid literal for int()` xatosi | `parent_id or None` yozilmagan (bo'sh satr ketgan) |
| `replies` topilmayapti shablonda | `related_name='replies'` yozilmagan yoki xato yozilgan |
| Javob formasi ishlamayapti | `{% csrf_token %}` yoki hidden input tushib qolgan |
| Migratsiya so'rayapti default qiymat | `null=True, blank=True` yozilmagan |

## Qo'shimcha savollarga tayyor turing

**"Javobga ham javob yozsa bo'ladimi?"** — bazada bo'ladi (parent istalgan
izohga ishora qilaveradi), lekin bizning shablon faqat 1 daraja ko'rsatadi.
Bu ataylab: YouTube ham shunday qiladi! Cheksiz ichma-ichlik uchun rekursiv
template (`{% include %}` o'zini o'zi chaqirishi) kerak — bu alohida,
murakkabroq mavzu. Qiziqqanlarga "django-mptt" paketini ayting.

**"Ota izoh o'chsa javoblari-chi?"** — `on_delete=CASCADE` tufayli birga
o'chadi. Buni adminda ko'rsatsa bo'ladi: ota izohni o'chirishda Django
"quyidagilar ham o'chadi" deb ro'yxatini ko'rsatadi.

---

## XULOSA (yakunda aytish uchun)

Butun funksiya = **1 ta maydon + 2 qator view + shablonda 1 ta yashirin input**.
Katta funksiyalar har doim ham katta kod degani emas — to'g'ri modellashtirish
hamma narsani soddalashtiradi.
