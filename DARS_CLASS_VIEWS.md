# VIDEO DARS QO'LLANMASI
# Viewlarni CLASS bilan yozish (Class-Based Views)

---

## Darsga kirish (o'quvchilarga tushuntirish)

Hozirgacha biz hamma viewni **funksiya** qilib yozdik:

```python
def home_page(request):
    ...
    return render(request, "index.html", context)
```

Bu ishlaydi. Lekin Djangoda ikkinchi yo'l ham bor — viewni **klass** qilib
yozish. Savol tug'iladi: nega? Farqi nima?

Eng katta farq bitta joyda ko'rinadi: **GET va POST**. Funksiya viewda biz
har safar shunday yozamiz:

```python
if request.method == 'POST':
    ...   # forma yuborilganda
else:
    ...   # sahifa ochilganda
```

Klass viewda esa bu `if` **umuman kerak emas**. Sahifa ochilsa Django o'zi
`get()` metodini chaqiradi, forma yuborilsa `post()` metodini. Kod ikkiga
ajraladi — toza va tartibli.

Bugun asosiy g'oya: **funksiya = bitta amal, klass = amallar guruhi**.

---

## 1-qadam. Eng kichik misol — TemplateView (bizda bor!)

Aslida biz klass viewni allaqachon ishlatganmiz. `contact` sahifasini eslang:

```python
# news/views.py — bu allaqachon bor
from django.views.generic import TemplateView

class ContactPage(TemplateView):
    template_name = 'contact.html'
```

Uchta narsani ta'kidlang:

| Qism | Ma'nosi |
|---|---|
| `class ContactPage` | View endi funksiya emas, klass |
| `TemplateView` | Djangoning tayyor klassi — "faqat shablon ko'rsat" degani |
| `template_name` | Qaysi HTMLni ko'rsatishni aytamiz, `return render` yozmaymiz |

`TemplateView` — hech qanday ma'lumot kerak bo'lmagan, faqat HTML
ko'rsatadigan sahifalar uchun. Aynan `contact` kabi.

---

## 2-qadam. urls.py — bitta farq: `.as_view()`

Funksiya viewni urls'ga to'g'ridan-to'g'ri yozamiz:

```python
path('', home_page, name='home'),
```

Klass viewda esa oxiriga `.as_view()` qo'shamiz:

```python
path('contact/', ContactPage.as_view(), name='c'),
```

O'quvchilarga sodda tushuntiring: `.as_view()` — bu klassni Django tushunadigan
oddiy funksiyaga aylantiradigan "tarjimon". Klassni to'g'ridan-to'g'ri url'ga
qo'yib bo'lmaydi, `.as_view()` bilan qo'yiladi. Shuni yodda tutsa bo'ldi.

**Xato belgisi:** `.as_view()` yozishni unutsangiz — `TypeError` yoki
"object is not callable" xatosi chiqadi. Sababi: klassni funksiya o'rniga
qo'ygansiz.

---

## 3-qadam. Oddiy funksiyani `View` klassiga aylantiramiz

Endi eng muhim g'oya. Bizda `home_page` funksiya view. Uni klassga
aylantiramiz. Buning uchun Djangoning eng asosiy klassi — `View`dan
foydalanamiz.

**AVVAL (funksiya):**

```python
def home_page(request):
    latest_new  = Article.published.all()[0]
    latest_new2 = Article.published.all()[1:5]
    context = {"latest_new": latest_new, "latest_new2": latest_new2}
    return render(request, "index.html", context)
```

**KEYIN (klass):**

```python
from django.views import View

class HomePage(View):
    def get(self, request):
        latest_new  = Article.published.all()[0]
        latest_new2 = Article.published.all()[1:5]
        context = {"latest_new": latest_new, "latest_new2": latest_new2}
        return render(request, "index.html", context)
```

Yonma-yon qo'yib ko'rsating — deyarli bir xil! Faqat 3 ta o'zgarish:

| Funksiya | Klass |
|---|---|
| `def home_page(request):` | `class HomePage(View):` + ichida `def get(self, request):` |
| `request` birinchi argument | endi `self, request` (klass shuni talab qiladi) |
| ichkarisi | **aynan o'zgarmadi** — ko'chirib qo'ydik |

Muhim g'oya: kod o'zgarmadi, faqat "o'ralishi" o'zgardi. `get()` metodi =
"sahifa ochilganda nima qilish". Django buni o'zi chaqiradi.

urls.py:

```python
path('', HomePage.as_view(), name='home'),
```

---

## 4-qadam. GET + POST bo'lgan viewda klassning kuchi ko'rinadi

Bizning `detail_page`da ham GET (sahifa ko'rsatish), ham POST (izoh yozish)
bor. Funksiyada ularni `if request.method == 'POST'` bilan ajratardik.
Klassda esa ikkita alohida metod bo'ladi — `if` yo'q!

**AVVAL (funksiya, qisqartirilgan):**

```python
def detail_page(request, slug):
    article = get_object_or_404(Article.published, slug=slug)
    comments = Comment.objects.filter(article=article, parent__isnull=True)

    if request.method == 'POST' and request.user.is_authenticated:
        body = request.POST.get('body')
        parent_id = request.POST.get('parent_id')
        if body:
            Comment.objects.create(article=article, body=body,
                                   author=request.user, parent_id=parent_id)
            return redirect('detail', slug=slug)

    return render(request, "single-page.html",
                  {"article": article, "comments": comments})
```

**KEYIN (klass — GET va POST ajraldi):**

```python
class DetailPage(View):

    def get(self, request, slug):
        article = get_object_or_404(Article.published, slug=slug)
        comments = Comment.objects.filter(article=article, parent__isnull=True)
        return render(request, "single-page.html",
                      {"article": article, "comments": comments})

    def post(self, request, slug):
        article = get_object_or_404(Article.published, slug=slug)
        if request.user.is_authenticated:
            body = request.POST.get('body')
            parent_id = request.POST.get('parent_id')
            if body:
                Comment.objects.create(article=article, body=body,
                                       author=request.user, parent_id=parent_id)
        return redirect('detail', slug=slug)
```

Doskada ko'rsating:

```
Foydalanuvchi sahifani OCHDI   →  Django   get()   ni chaqiradi
Foydalanuvchi formani YUBORDI  →  Django   post()  ni chaqiradi
```

Uchta g'oyani ta'kidlang:

1. **`if request.method == 'POST'` YO'QOLDI.** Django endi o'zi qaysi metodni
   chaqirishni biladi. Kodimiz tozalandi.

2. **`get()` faqat ko'rsatadi, `post()` faqat saqlaydi.** Har biri bitta ish
   qiladi. Buzilsa qayerdaligini darrov topasiz.

3. **`slug` ikkalasida ham bor.** URLdan kelgan qiymat har ikkala metodga ham
   uzatiladi (`self, request, slug`).

> Eslatma (o'quvchi so'rasa): funksiyadagi "ko'rishlar sonini oshirish"
> (views_count) qismini `get()` ichiga ko'chirsangiz bo'ladi — chunki u faqat
> sahifa ochilganda ishlashi kerak. Aynan mos joyi — `get()`.

urls.py:

```python
path('new/<slug:slug>/', DetailPage.as_view(), name='detail'),
```

---

## 5-qadam. To'liq urls.py (yakuniy ko'rinish)

```python
from django.urls import path
from .views import HomePage, DetailPage, ContactPage, SportNewsPage

urlpatterns = [
    path('', HomePage.as_view(), name='home'),
    path('sports/', SportNewsPage.as_view(), name='sports'),
    path('contact/', ContactPage.as_view(), name='c'),
    path('new/<slug:slug>/', DetailPage.as_view(), name='detail'),
]
```

Bitta qoidani takrorlang: **har bir klass viewdan keyin `.as_view()`**.
Boshqa hech narsa o'zgarmaydi — `name`lar o'sha-o'sha, shablonlar o'sha-o'sha.

---

## 6-qadam. Test (videoda jonli)

1. Serverni qayta ishga tushiring: `python manage.py runserver`
2. Bosh sahifani oching — ishlashi kerak (endi `HomePage` klass ishlayapti)
3. Biror maqolani oching — izohlar ko'rinadi (`get()` ishladi)
4. Izoh yozib yuboring — saqlanadi (`post()` ishladi)
5. O'quvchilarga ayting: "Sahifa **aynan bir xil** ishlayapti. Foydalanuvchi
   farqni sezmaydi. Biz faqat kodni tozaladik."

---

## Xatolar lug'ati (o'quvchilar yozadigan xatolar)

| Xato / belgi | Sabab |
|---|---|
| `... object is not callable` | urls'da `.as_view()` yozilmagan |
| `get() takes 1 positional argument...` | Metodda `self` yozilmagan (`def get(request)` xato) |
| `slug` topilmayapti | Metodga `slug` argument sifatida qo'shilmagan |
| Forma yuborilganda 405 xatosi | `post()` metodi yozilmagan, faqat `get()` bor |
| `import` xatosi | urls.py'da eski funksiya nomi (`home_page`) qolib ketgan |

---

## Qo'shimcha savollarga tayyor turing

**"Qaysi biri yaxshiroq — funksiyami, klassmi?"** — ikkalasi ham to'g'ri!
Kichik, oddiy sahifaga funksiya tez. GET/POST aralashgan, kattaroq
sahifalarga klass tozaroq. Ko'p professional loyihalar klassni tanlaydi.

**"TemplateView, ListView degan nimalar?"** — bu Djangoning TAYYOR klasslari.
Masalan `ListView` — ro'yxat ko'rsatish uchun (biz `get` ichida qo'lda
yozgan narsani o'zi qiladi). Hozircha biz `View`dan boshladik, chunki u eng
tushunarli: get bor, post bor, tamom. Tayyor generic viewlar — keyingi dars.

**"`self` nima?"** — klass ichidagi har bir metodning birinchi so'zi. Hozircha
"shunchaki har doim yoziladi" deb qabul qiling. Chuqurroq tushuntirish —
OOP (klasslar) darsida.

---

## XULOSA (yakunda aytish uchun)

Funksiyani klassga aylantirish = **`def view(request)` → `class View(View)`
+ ichida `get()`**. GET va POST aralashsa — ikkita alohida metod, `if` yo'q.
urls'da esa faqat `.as_view()` qo'shiladi. Kod o'zgarmaydi — faqat toza va
tartibli o'raladi.