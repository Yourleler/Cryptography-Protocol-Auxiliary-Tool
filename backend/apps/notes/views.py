from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.notes.models import Note
from apps.notes.serializers import NoteSerializer


class NoteListView(APIView):
    def get(self, request):
        case_id = request.query_params.get('case_id')
        notes = Note.objects.filter(user=request.user)
        if case_id:
            notes = notes.filter(case_id=case_id)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        total = notes.count()
        notes = notes[(page - 1) * page_size:page * page_size]
        serializer = NoteSerializer(notes, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})

    def post(self, request):
        serializer = NoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response({'code': 200, 'message': '笔记保存成功', 'data': serializer.data})


class NoteDetailView(APIView):
    def get(self, request, pk):
        try:
            note = Note.objects.get(pk=pk, user=request.user)
        except Note.DoesNotExist:
            return Response({'code': 404, 'message': '笔记不存在'}, status=status.HTTP_404_NOT_FOUND)
        serializer = NoteSerializer(note)
        return Response({'code': 200, 'data': serializer.data})

    def put(self, request, pk):
        try:
            note = Note.objects.get(pk=pk, user=request.user)
        except Note.DoesNotExist:
            return Response({'code': 404, 'message': '笔记不存在'}, status=status.HTTP_404_NOT_FOUND)
        serializer = NoteSerializer(note, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'code': 200, 'message': '更新成功', 'data': serializer.data})

    def delete(self, request, pk):
        Note.objects.filter(pk=pk, user=request.user).delete()
        return Response({'code': 200, 'message': '删除成功'})


class CaseNotesView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, case_id):
        notes = Note.objects.filter(case_id=case_id)
        serializer = NoteSerializer(notes, many=True)
        return Response({'code': 200, 'data': serializer.data})
