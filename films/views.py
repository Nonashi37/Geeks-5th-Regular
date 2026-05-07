from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Film
from .serializers import FilmListSerializer, FilmDetailSerializer
from rest_framework import status
from django.shortcuts import get_object_or_404

@api_view(['GET', 'PUT', 'DELETE'])
def film_detail_api_view(request, id):
    # Pro way try exept:
    film = get_object_or_404(Film, id = id)

    if request.method == 'GET':
        data = FilmDetailSerializer(film, many=False).data
        return Response(data=data)
    
    elif request.method == 'DELETE':
        film.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    elif request.method == 'PUT':
        #this tells DRF: "Update this film with THESE new values. pls"
        serializer = FilmDetailSerializer(instance=film, data=request.data)

        if serializer.is_valid():
            # .save() handles everything: titles, raitng, and even the many-to-many genres!
            serializer.save()
            return Response(data=serializer.data, status=status.HTTP_200_OK)
        
     # if the user send a string for 'rating' instaed of float, this catches it.   
    return Response(data=serializer.errors, status=status.HTTP_400_BAD_REQUEST)









@api_view(['GET', 'POST'])
def film_list_create_api_view(request):
    if request.method == 'GET':
        # step 1: collect files (QuerySet)
        films = Film.objects.select_related('director').prefetch_related('genres', 'reviews').all()

        # step 2: reformat filsm to list of dictionary
        data = FilmListSerializer(films, many=True).data

        # step 3: return response
        return Response(
            data=data, # list, dict
        )
    elif request.method == 'POST':
        # step 1: receive data
        title = request.data.get('title')
        text = request.data.get('text')
        release_year = request.data.get('release_year')
        rating = request.data.get('rating')
        is_hit = request.data.get('is_hit')
        director_id = request.data.get('director_id')
        genres = request.data.get('genres')


        # step 2: create fiflm
        film = Film.objects.create(
            title = title,
            text = text,
            release_year = release_year,
            rating = rating,
            is_hit = is_hit,
            director_id = director_id,

        )
        film.genres.set(genres)
        film.save()


        # step3: return response
        return Response(
            status=status.HTTP_201_CREATED,
            data=FilmDetailSerializer(film).data

        )