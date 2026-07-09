# VIDEO DARS QO'LLANMASI
# Maqolaga LIKE bosish + likelar sonini ko'rsatish

---

## Darsga kirish (o'quvchilarga tushuntirish)

Instagram, YouTube — hamma joyda "like" bor. Bir bosasiz — yonadi, yana
bosasiz — o'chadi. Va yonida **nechta odam bosgani** yoziladi.

Bugun aynan shuni yasaymiz. Ikkita qoidani doskaga yozing:

```
1) Bir odam bitta maqolaga faqat BIR MARTA like bosa oladi
2) Yana bossa — like OLINADI (o'chadi). Buni "toggle" deyiladi.
```

Muhim savol: bu ma'lumotni qayerda saqlaymiz? Javob: yangi jadval —
**qaysi user, qaysi maqolaga** like bosgani. Bitta like = bitta qator.
Like olinsa — qator o'chadi. Nechta like? — shu maqolaning qatorlarini
sanaymiz.

---

## 1-qadam. Model (interactions/models.py) — bizda tayyor!

Like modeli allaqachon yozilgan. Uni birga o'qib chiqamiz:

```python
class Like(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='likes')
    user    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('article', 'user')
```

Har bir qatorni tushuntiring:

| Qism | Ma'nosi |
|---|---|
| `article` (FK) | Qaysi maqolaga like bosilgani |
| `user` (FK) | Kim bosgani |
| `related_name='likes'` | Teskari o'qish nomi: `article.likes.all()` — "shu maqolaning likelari" |
| `unique_together = ('article', 'user')` | **Eng muhim qator!** Bir user + bir maqola juftligi faqat BIR marta bo'ladi. Ikki marta like bosib bo'lmaydi — baza ruxsat bermaydi |
| `on_delete=CASCADE` | Maqola yoki user o'chsa, likelari ham o'chadi |

`unique_together` — bizning 1-qoidani (bir marta bosish) **baza darajasida**
kafolatlaydi. Kod xato qilsa ham, baza ikkinchi likeni kiritmaydi.

Agar migratsiya qilinmagan bo'lsa:

```bash
python manage.py makemigrations interactions
python manage.py migrate
```

---

## 2-qadam. Like view — KLASS bilan yozamiz (interactions/views.py)

Like bosish — bu POST amali (ma'lumot o'zgaradi), shuning uchun viewni klass
qilib, `post()` metodi bilan yozamiz. O'tgan darsdagi `View` klassini eslang.

```python
from django.views import View
from django.shortcuts import get_object_or_404, redirect
from news.models import Article
from .models import Like

class LikeArticle(View):
    def post(self, request, slug):
        article = get_object_or_404(Article, slug=slug)

        # bor bo'lsa oladi, yo'q bo'lsa yaratadi
        like, created = Like.objects.get_or_create(article=article, user=request.user)

        # allaqachon bor edi (created=False) → demak toggle: o'chiramiz
        if not created:
            like.delete()

        return redirect('detail', slug=slug)
```

Butun sirning kaliti — **`get_or_create`**. Uni sekin tushuntiring:

| Holat | `get_or_create` nima qiladi | `created` qiymati |
|---|---|---|
| User birinchi marta bosdi | Yangi like YARATADI | `True` |
| User ikkinchi marta bosdi | Bor likeni TOPADI (yaratmaydi) | `False` |

Mantiq juda sodda:
- `created == True` → yangi like tug'ildi, ish tamom (like bosildi)
- `created == False` → allaqachon bor ekan → **o'chiramiz** (like olindi)

Shu 3 qatorda butun "toggle" mantig'i turibdi. `if` shovqini yo'q.

> Diqqat: `get_or_create` ikkita qiymat qaytaradi — `obyekt, created`.
> Shuning uchun `like, created =` deb ikkalasini olamiz.

---

## 3-qadam. URL (interactions/urls.py)

`interactions` ilovasida hali urls.py bo'lmasa, yangi fayl yarating:

```python
# interactions/urls.py
from django.urls import path
from .views import LikeArticle

urlpatterns = [
    path('like/<slug:slug>/', LikeArticle.as_view(), name='like'),
]
```

Va uni asosiy urls.py'ga ulaymiz (config/urls.py):

```python
urlpatterns = [
    ...
    path('', include('interactions.urls')),
]
```

`.as_view()`ni yana ta'kidlang — klass view, demak `.as_view()` shart.

---

## 4-qadam. Shablon — like tugmasi + son (templates/single-page.html)

Maqola matnidan keyin, izohlardan oldin qo'shamiz:

```html
<!-- LIKE tugmasi -->
{% if request.user.is_authenticated %}
    <form method="POST" action="{% url 'like' article.slug %}">
        {% csrf_token %}
        <button type="submit">
            {% if liked %} ❤️ {% else %} 🤍 {% endif %}
            {{ article.likes.count }}
        </button>
    </form>
{% else %}
    <p>🤍 {{ article.likes.count }} (like bosish uchun kiring)</p>
{% endif %}
```

Ikkita muhim g'oyani ta'kidlang:

1. **`{{ article.likes.count }}`** — likelar soni. Hech qanday qo'shimcha kod
   yozmadik! `related_name='likes'` tufayli Django o'zi sanaydi. `.count` =
   "nechta qator bor".

2. **`{% if liked %} ❤️ {% else %} 🤍 {% endif %}`** — foydalanuvchi bosган
   bo'lsa to'la yurak, bosmagan bo'lsa bo'sh yurak. Bu `liked` degan qiymat
   qayerdan keladi? — viewdan uzatishimiz kerak (keyingi qadam).

---

## 5-qadam. `liked` qiymatini viewdan uzatamiz (news/views.py)

Foydalanuvchi shu maqolaga like bosganmi-yo'qmi — buni `detail` view aytib
beradi. `DetailPage` klassining `get()` metodiga bitta qator qo'shamiz:

```python
class DetailPage(View):
    def get(self, request, slug):
        article = get_object_or_404(Article.published, slug=slug)
        comments = Comment.objects.filter(article=article, parent__isnull=True)

        # shu user shu maqolaga like bosganmi?
        liked = request.user.is_authenticated and article.likes.filter(user=request.user).exists()

        return render(request, "single-page.html", {
            "article": article,
            "comments": comments,
            "liked": liked,
        })
```

`liked` qatorini o'qib bering:

| Qism | Ma'nosi |
|---|---|
| `request.user.is_authenticated and ...` | Avval tekshiramiz: umuman kirganmi? Kirmagan mehmonда like bo'lmaydi |
| `article.likes.filter(user=request.user)` | Shu maqolaning likelari orasidan shu userникини qidiramiz |
| `.exists()` | "Bormi?" degan savol — `True` yoki `False` qaytaradi. Butun ro'yxatni olmaydi, shuning uchun tez |

`and` bilan bog'laganimizning sababi: agar mehmon (kirmagan) bo'lsa, birinchi
qism `False` bo'ladi va Django ikkinchi qismni umuman tekshirmaydi — xato
chiqmaydi.

---

## 6-qadam. Test (videoda jonli)

1. Saytga kiring, biror maqolani oching
2. Bo'sh yurak 🤍 va `0` turibdi
3. Like bosing → to'la yurak ❤️ va `1` bo'ldi
4. Yana bosing → bo'sh yurak 🤍 va `0` (toggle ishladi!)
5. Ikkinchi brauzer (incognito) bilan boshqa userdan kiring, like bosing →
   son `2` bo'ladi
6. **Adminni ko'rsating:** `/admin/` → Likes jadvalida qatorlar paydo bo'lgani
   va like olinganda qator o'chgani ko'rinadi
7. Chиqib turib (mehmon) sahifani oching → tugma yo'q, faqat son ko'rinadi

---

## Xatolar lug'ati (o'quvchilar yozadigan xatolar)

| Xato / belgi | Sabab |
|---|---|
| `UNIQUE constraint failed` | `get_or_create` o'rniga `create` ishlatilgan — ikkinchi like baza qoidasini buzdi |
| `too many values to unpack` | `like, created = get_or_create(...)` da bitta qiymatga olingan (`like = ...`) |
| Son ko'rinmayapti | `related_name='likes'` bilan `article.likes.count` mos emas |
| Like bosilganda 405 xato | Viewda `post()` emas `get()` yozilgan, yoki formada `method="POST"` yo'q |
| Mehmonда xato chiqadi | `liked`da `is_authenticated and` qismi tushib qolgan |
| Tugma ishlamayapti | `{% csrf_token %}` unutilgan |

---

## Qo'shimcha savollarga tayyor turing

**"Nega like uchun alohida jadval? `Article`ga `likes` degan raqam
qo'ysak bo'lmaydimi?"** — bo'lmaydi. Oddiy raqamда faqat "nechta" saqlanadi,
lekin "KIM bosgani" saqlanmaydi. U holda bir odam 1000 marta bosaverar edi.
Jadval har bir odamni eslab qoladi — shuning uchun bir marta.

**"Like sonini har safar sanash sekin emasmi?"** — bizning hajmda umuman
sezilmaydi. Millionlab like bo'lsa optimizatsiya usullari bor
(`annotate`, cache), lekin bu ilg'or mavzu. Hozircha `.count` yetarli.

**"AJAX bilan sahifa yangilanmasdan qilsa bo'ladimi?"** — ha, JavaScript
bilan. Lekin biz avval eng sodda, ishlaydiganini yasadik. AJAX — keyingi,
alohida dars.

---

## XULOSA (yakunda aytish uchun)

Like tizimi = **1 ta jadval (`unique_together`) + `get_or_create` bilan 3
qatorli klass view + shablonda `.likes.count`**. Butun "toggle" mantig'i
`get_or_create`ning `created` qiymatida yashiringan: bor edi — o'chir, yo'q
edi — qo'sh. Sodda modellashtirish yana hammasini osonlashtirdi.