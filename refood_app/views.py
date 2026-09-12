import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.db.models import Sum, Min, Count
from django.db.models.functions import TruncDate, ExtractWeekDay
from datetime import datetime, timedelta, date

from .forms import MenuPrincipalForm,EntradasForm,SalidasForm
from .models import AlEnt,Donante,TipoAl,AlSal,Benef,Checkout
from .data_utils import get_all_entries_data_for_frontend, get_overall_statistics_data # Importar las nuevas funciones

@login_required
def redirigir_por_grupo(request):
    if request.user.groups.filter(name='Administradores').exists():
        return redirect('/admin')
    else:
        return redirect('menu_principal')


@login_required
def menu_principal(request):
    return render(request, 'refood_app/menu_principal.html', {'form': MenuPrincipalForm()})


def entradas(request):
    # if this is a POST request we need to process the form data
    if request.method == 'POST':
        form = EntradasForm(request.POST)
        if form.is_valid():
            # Obtener datos del formulario
            peso = form.cleaned_data['peso']
            fecha_llegada = form.cleaned_data['fecha_llegada']
            donante_id = form.cleaned_data['donante']
            tipo_al_id = form.cleaned_data['nombre_alimento']

            # Crear instancia del modelo
            AlEnt.objects.create(
                peso=peso,
                donante=Donante.objects.get(id=donante_id),
                tipo_al=TipoAl.objects.get(id=tipo_al_id),
                fecha_y_hora_entrada=fecha_llegada,
                fecha_y_hora_recogida=fecha_llegada,
                fecha_y_hora_preparacion=fecha_llegada,
            )

            return redirect('entradas')


    form = EntradasForm()
    print("DEBUG CHOICES:", list(form.fields['nombre_alimento'].choices))
    return render(request, 'refood_app/entradas.html', {
            'form': form,
        })

def salidas(request):
    # if this is a POST request we need to process the form data
    if request.method == 'POST':
        form = SalidasForm(request.POST)
        if form.is_valid():
            fecha_salida = form.cleaned_data['fecha_salida']
            beneficiario_id = form.cleaned_data['beneficiario']
            al_entradas_ids = form.cleaned_data['al_entrada']

            beneficiario = Benef.objects.get(id=beneficiario_id)

            for al_ent_id in al_entradas_ids:
                al_ent = AlEnt.objects.get(id=al_ent_id)
                AlSal.objects.create(
                    fecha_salida=fecha_salida,
                    benef=beneficiario,
                    al_ent=al_ent
                )

            tuppers_entrada = form.cleaned_data['num_tuppers_entrada']
            tuppers_salida = form.cleaned_data['num_tuppers_salida']
            asistencia = form.cleaned_data['asistencia']
            incidencia = form.cleaned_data['incidencia']

            Checkout.objects.create(
                fecha_salida=fecha_salida,
                benef = beneficiario,
                tupper_entrada = tuppers_entrada,
                tupper_salida = tuppers_salida,
                asistencia = asistencia,
                incidencia = incidencia
            )

            return redirect('salidas')

        else:
            # Si form.is_valid() da False, imprime los errores en consola para depurar
            print(form.errors)

    form = SalidasForm()
    return render(request, 'refood_app/salidas.html', {
            'form': form,
        })

@login_required
def estadisticas(request):
    # Obtener todos los datos de AlEnt para procesar en el cliente
    all_entries_data = get_all_entries_data_for_frontend()
    overall_stats = get_overall_statistics_data()

    context = {
        'all_entries_json': json.dumps(all_entries_data),
        'overall_stats_json': json.dumps(overall_stats),
    }
    return render(request, 'refood_app/estadisticas.html', context)
