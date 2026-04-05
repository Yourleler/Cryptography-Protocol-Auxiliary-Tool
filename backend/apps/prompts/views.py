from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.prompts.models import PromptTemplate, TemplateEvaluation
from apps.prompts.serializers import (
    PromptTemplateSerializer, PromptTemplateListSerializer, TemplateEvaluationSerializer
)
from apps.system.utils import log_action


class PublicTemplateListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        proof_type = request.query_params.get('proof_type', '')
        keyword = request.query_params.get('keyword', '')
        templates = PromptTemplate.objects.filter(status='approved')
        if proof_type:
            templates = templates.filter(proof_type=proof_type)
        if keyword:
            templates = templates.filter(name__icontains=keyword)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        total = templates.count()
        templates = templates[(page - 1) * page_size:page * page_size]
        serializer = PromptTemplateListSerializer(templates, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})


class PublicTemplateDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, pk):
        try:
            tpl = PromptTemplate.objects.get(pk=pk, status='approved')
        except PromptTemplate.DoesNotExist:
            return Response({'code': 404, 'message': '模板不存在'}, status=status.HTTP_404_NOT_FOUND)
        serializer = PromptTemplateSerializer(tpl)
        return Response({'code': 200, 'data': serializer.data})


class TemplateManageView(APIView):
    def get(self, request):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        if request.user.role == 'admin':
            templates = PromptTemplate.objects.all()
        else:
            templates = PromptTemplate.objects.filter(author=request.user)
        status_filter = request.query_params.get('status', '')
        if status_filter:
            templates = templates.filter(status=status_filter)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        total = templates.count()
        templates = templates[(page - 1) * page_size:page * page_size]
        serializer = PromptTemplateListSerializer(templates, many=True)
        return Response({'code': 200, 'data': {'list': serializer.data, 'total': total}})

    def post(self, request):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        if request.user.role != 'admin' and data.get('status') not in (None, '', 'draft', 'pending'):
            data['status'] = 'draft'
        serializer = PromptTemplateSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        obj = serializer.save(author=request.user)
        log_action(request.user, '创建模板', 'template', obj.id, f'创建模板「{obj.name}」', request)
        return Response({'code': 200, 'message': '创建成功', 'data': serializer.data})


class TemplateDetailManageView(APIView):
    def get(self, request, pk):
        try:
            tpl = PromptTemplate.objects.get(pk=pk)
        except PromptTemplate.DoesNotExist:
            return Response({'code': 404, 'message': '模板不存在'}, status=status.HTTP_404_NOT_FOUND)
        if request.user.role == 'admin' or tpl.author == request.user:
            serializer = PromptTemplateSerializer(tpl)
            return Response({'code': 200, 'data': serializer.data})
        return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)

    def put(self, request, pk):
        try:
            tpl = PromptTemplate.objects.get(pk=pk)
        except PromptTemplate.DoesNotExist:
            return Response({'code': 404, 'message': '模板不存在'}, status=status.HTTP_404_NOT_FOUND)
        if request.user.role != 'admin' and tpl.author != request.user:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        if request.user.role != 'admin' and data.get('status') not in (None, '', 'draft', 'pending'):
            data['status'] = tpl.status
        serializer = PromptTemplateSerializer(tpl, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_action(request.user, '更新模板', 'template', pk, f'更新模板「{tpl.name}」', request)
        return Response({'code': 200, 'message': '更新成功', 'data': serializer.data})

    def delete(self, request, pk):
        try:
            tpl = PromptTemplate.objects.get(pk=pk)
        except PromptTemplate.DoesNotExist:
            return Response({'code': 404, 'message': '模板不存在'}, status=status.HTTP_404_NOT_FOUND)
        if request.user.role != 'admin' and tpl.author != request.user:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        name = tpl.name
        tpl.delete()
        log_action(request.user, '删除模板', 'template', pk, f'删除模板「{name}」', request)
        return Response({'code': 200, 'message': '删除成功'})


class TemplateAuditView(APIView):
    def put(self, request, pk):
        if request.user.role != 'admin':
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        try:
            tpl = PromptTemplate.objects.get(pk=pk)
        except PromptTemplate.DoesNotExist:
            return Response({'code': 404, 'message': '模板不存在'}, status=status.HTTP_404_NOT_FOUND)
        action = request.data.get('action')
        if action == 'approve':
            tpl.status = 'approved'
        elif action == 'reject':
            tpl.status = 'rejected'
        else:
            return Response({'code': 400, 'message': '无效操作'}, status=status.HTTP_400_BAD_REQUEST)
        tpl.save()
        label = '通过' if action == 'approve' else '拒绝'
        log_action(request.user, f'审核模板({label})', 'template', pk, f'{label}模板「{tpl.name}」', request)
        return Response({'code': 200, 'message': '审核完成'})


class TemplateUseView(APIView):
    def post(self, request, pk):
        try:
            tpl = PromptTemplate.objects.get(pk=pk, status='approved')
        except PromptTemplate.DoesNotExist:
            return Response({'code': 404, 'message': '模板不存在'}, status=status.HTTP_404_NOT_FOUND)
        tpl.usage_count += 1
        tpl.save(update_fields=['usage_count'])
        return Response({'code': 200, 'data': {'content': tpl.content, 'name': tpl.name}})


class TemplateEvaluationView(APIView):
    def get(self, request, pk):
        evals = TemplateEvaluation.objects.filter(template_id=pk).order_by('-created_at')
        serializer = TemplateEvaluationSerializer(evals, many=True)
        return Response({'code': 200, 'data': serializer.data})

    def post(self, request, pk):
        if request.user.role not in ['developer', 'admin']:
            return Response({'code': 403, 'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
        serializer = TemplateEvaluationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(evaluator=request.user, template_id=pk)
        return Response({'code': 200, 'message': '评估提交成功'})
