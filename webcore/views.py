from django.core.signing import TimestampSigner, dumps, loads
from django.http import HttpResponse
from django.shortcuts import render, redirect


# Create your views here.
def home(request):
    return render(request, 'webcore/home.html')


def cookie_demo(request):
    ctx={
        'raw_cookies': request.COOKIES,
    }
    return render(request, 'webcore/cookie_demo.html', ctx)

def cookie_set(request):
    resp=redirect('cookie_demo')
    resp.set_cookie("theme","dark",max_age=60*60*24*30,httponly=True)  # 30 days
    return resp

def cookie_delete(request):
    resp=redirect('cookie_demo')
    resp.delete_cookie("theme")
    return resp


def session_demo(request):
    ctx={
        'session_key': request.session.session_key,
        'session_data': request.session.items(),
        'cookie_age': request.session.get_expiry_age(),
        'cookie_date': request.session.get_expiry_date(),

    }
    return render(request, 'webcore/session_demo.html', ctx)


def session_counter(request):
    n=request.session.get('visits',0) + 1
    request.session['visits'] = n
    return  HttpResponse(f'visit number: {n}')

def session_set_expiry(request):
    request.session.set_expiry(60*60)  # 1 hour
    return HttpResponse('Session expiry set to 1 hour')

def session_flush(request):
    request.session.flush()
    return HttpResponse('Session flushed')


def session_cycle(request):
    request.session.cycle_key()
    return redirect('session_demo')


def session_test_cookie(request):
    request.session.set_test_cookie()
    return HttpResponse('Test cookie set, please reload the page.')

#debug
#info
#warning
#error
#success
from django.contrib import messages

def message_demo(request):
    return render(request, 'webcore/message_demo.html')


def message_success(request):
    messages.success(request, 'This is a success message!')
    return redirect('message_demo')

def message_error(request):
    messages.error(request, 'This is a error message!')
    return redirect('message_demo')

def message_custom(request):
    messages.add_message(request, 25, 'This is a custom message!')
    return redirect('message_demo')


def signing_demo(request):
    return render(request, 'webcore/signing_demo.html')


def signing_make_token(request):
    signer=TimestampSigner(salt='email')
    token=signer.sign('user_id = 12342') #Только строка
    return HttpResponse(token)


def signing_pack_payload(request):
    signed=dumps(12345,salt='api')
    data=loads(signed, salt='api')
    return HttpResponse(f"Signed data: {signed}<br>Unpacked data: {data}")

def cookie_set_signed(request):
    resp=redirect('cookie_demo')
    resp.set_signed_cookie("promo_code","summer2021",salt="hi", max_age=60*60*24*30, httponly=True)
    return resp


def signing_list(request):
    data = ['Matrix', 'Inception', 'Interstellar']
    signed = dumps(data, salt='films')
    unpacked = loads(signed, salt='films')

    return HttpResponse(f"""
        <b>Signed list:</b> {signed}<br>
        <b>Unpacked list:</b> {unpacked}
    """)


from django.shortcuts import render, redirect
from django.core.files import File
from .models import Photo
from .forms import PhotoForm
from PIL import Image
import os
def upload_photo(request):
    if request.method == 'POST':
        form = PhotoForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES['image']

            # 🧱 Низкоуровневое сохранение
            path = os.path.join('media/uploads', uploaded_file.name)
            with open(path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)

            # Сохраняем запись в базе
            photo = Photo(image='uploads/' + uploaded_file.name)
            photo.save()

            return redirect('photo_list')
    else:
        form = PhotoForm()

    return render(request, 'upload_photo.html', {'form': form})


def photo_list(request):
    photos = Photo.objects.all()
    return render(request, 'webcore/photo_list.html', {'photos': photos})


def upload_photo(request):
    if request.method == "POST" and request.FILES.get("image"):
        uploaded_file = request.FILES["image"]

        upload_dir = os.path.join("media", "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        path = os.path.join(upload_dir, uploaded_file.name)

        with open(path, "wb+") as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)

        photo = Photo(image=f"uploads/{uploaded_file.name}")
        photo.save()

        return redirect("photo_list")

    return render(request, "webcore/upload_photo.html")


